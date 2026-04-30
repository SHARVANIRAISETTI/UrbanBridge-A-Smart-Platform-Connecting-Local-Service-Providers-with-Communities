from datetime import timedelta

from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy, reverse
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import CreateView, UpdateView, ListView, DetailView, View
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.http import JsonResponse
from .models import Booking, Payment, ReviewImage
from .forms import BookingRequestForm, BookingStatusForm, ReviewForm
from services.models import Service

from .tasks import process_payment, send_booking_email

from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

class BookingCreateView(LoginRequiredMixin, CreateView):
    model = Booking
    form_class = BookingRequestForm
    template_name = 'bookings/booking_form.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['service'] = get_object_or_404(Service, id=self.kwargs['service_id'])
        return context

    def form_valid(self, form):
        service = get_object_or_404(Service, id=self.kwargs['service_id'])
        form.instance.user = self.request.user
        form.instance.service = service
        form.instance.artisan = service.artisan
        
        try:
            # Manually call clean to trigger conflict detection
            form.instance.clean()
        except ValidationError as e:
            form.add_error(None, e)
            return self.form_invalid(form)
            
        # Calculate final booking price including demand and distance
        form.instance.final_price = form.instance.calculate_dynamic_price()

        messages.success(self.request, "Booking requested successfully!")
        response = super().form_valid(form)

        payment_method = self.request.POST.get('payment_method', 'card')
        payment_timing = self.request.POST.get('payment_timing', 'prepayment')
        payment_status = Payment.Status.COMPLETED if payment_timing == 'prepayment' else Payment.Status.PENDING

        Payment.objects.create(
            booking=self.object,
            amount=self.object.final_price,
            status=payment_status,
        )

        if payment_timing == 'prepayment':
            process_payment.delay(self.object.id, str(self.object.final_price))
            messages.info(self.request, "Prepayment selected. Your payment will be processed now.")
        else:
            messages.info(self.request, "Postpayment selected. Your booking is requested and payment will be collected after service completion.")

        send_booking_email.delay(self.object.id, 'confirmation')
        
        return response
        
    def get_success_url(self):
        return reverse('user_dashboard')

class ArtisanBookingListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    model = Booking
    template_name = 'bookings/artisan_booking_list.html'
    context_object_name = 'bookings'
    
    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.role == 'ARTISAN'
        
    def get_queryset(self):
        return Booking.objects.filter(artisan__user=self.request.user).order_by('-created_at')

class BookingUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Booking
    form_class = BookingStatusForm
    template_name = 'bookings/booking_status_form.html'
    
    def test_func(self):
        # Only the artisan for this booking can update its status
        booking = self.get_object()
        return self.request.user.is_authenticated and self.request.user.role == 'ARTISAN' and self.request.user == booking.artisan.user

    def form_valid(self, form):
        messages.success(self.request, "Booking status updated.")
        response = super().form_valid(form)
        
        # Send WebSocket notification
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            f"user_{self.object.user.id}",
            {
                'type': 'notification_message',
                'message': f"Your booking for {self.object.service.name} is now {self.object.get_status_display()}.",
                'title': 'Booking Update',
            }
        )
        
        return response
        
    def get_success_url(self):
        return reverse('artisan_booking_list')

class BookingCancelView(LoginRequiredMixin, UserPassesTestMixin, View):
    def test_func(self):
        booking = get_object_or_404(Booking, pk=self.kwargs['pk'])
        return self.request.user.is_authenticated and self.request.user == booking.user

    def post(self, request, *args, **kwargs):
        booking = get_object_or_404(Booking, pk=self.kwargs['pk'])
        booking.cancel_booking(reason='User cancelled within 2 hours' if timezone.now() + timedelta(hours=2) >= booking.start_time else 'User cancelled')
        messages.success(request, "Booking cancelled successfully. A refund request has been created.")
        return redirect('user_dashboard')

def artisan_busy_slots(request, artisan_id):
    # Fetch all confirmed/in-progress bookings for this artisan
    busy_slots = Booking.objects.filter(
        artisan_id=artisan_id,
        status__in=[Booking.Status.ACCEPTED, Booking.Status.PENDING]
    ).values('start_time', 'end_time')
    
    # We serialize the dates manually if needed, or JsonResponse can handle dicts, 
    # but datetime objects need to be converted to ISO format strings.
    formatted_slots = [
        {
            'start_time': slot['start_time'].isoformat(),
            'end_time': slot['end_time'].isoformat()
        }
        for slot in busy_slots
    ]
    
    return JsonResponse(formatted_slots, safe=False)
@login_required
def submit_review(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    if request.user != booking.user:
        messages.error(request, "You are not allowed to review this booking.")
        return redirect('user_dashboard')

    if booking.status != Booking.Status.COMPLETED:
        messages.error(request, "You can only leave a review after a completed service.")
        return redirect('user_dashboard')

    if hasattr(booking, 'review'):
        messages.info(request, "You have already submitted a review for this booking.")
        return redirect('user_dashboard')

    if request.method == 'POST':
        form = ReviewForm(request.POST, request.FILES)
        if form.is_valid():
            review = form.save(commit=False)
            review.booking = booking
            review.save()

            for image_file in request.FILES.getlist('images'):
                ReviewImage.objects.create(review=review, image=image_file)

            messages.success(request, "Thank you! Your review has been submitted.")
            return redirect('user_dashboard')
    else:
        form = ReviewForm()

    return render(request, 'bookings/review_form.html', {
        'booking': booking,
        'form': form,
    })

@login_required
def generate_invoice(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    if request.user != booking.user and request.user != booking.artisan.user:
        messages.error(request, "You are not allowed to view this invoice.")
        return redirect('user_dashboard')

    if booking.status != Booking.Status.COMPLETED:
        messages.error(request, "Invoice is only available for completed bookings.")
        return redirect('user_dashboard')

    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib import colors
    from io import BytesIO
    from django.http import HttpResponse

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    elements = []

    # Title
    title = Paragraph("UrbanBridge Service Invoice", styles['Title'])
    elements.append(title)
    elements.append(Spacer(1, 12))

    # Invoice details
    invoice_data = [
        ['Invoice Number:', f'INV-{booking.id}'],
        ['Date:', booking.created_at.strftime('%Y-%m-%d')],
        ['Service:', booking.service.name],
        ['Artisan:', booking.artisan.user.username],
        ['Customer:', booking.user.username],
        ['Start Time:', booking.start_time.strftime('%Y-%m-%d %H:%M')],
        ['End Time:', booking.end_time.strftime('%Y-%m-%d %H:%M')],
        ['Total Amount:', f'₹{booking.final_price}'],
        ['Payment Status:', booking.payment_status],
    ]

    table = Table(invoice_data, colWidths=[120, 300])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 14),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    elements.append(table)

    doc.build(elements)

    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="invoice_{booking.id}.pdf"'
    return response


@login_required
def invoice_preview(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    if request.user != booking.user and request.user != booking.artisan.user:
        messages.error(request, "You are not allowed to view this invoice.")
        return redirect('user_dashboard')

    if booking.status != Booking.Status.COMPLETED:
        messages.error(request, "Invoice is only available for completed bookings.")
        return redirect('user_dashboard')

    return render(request, 'bookings/invoice_preview.html', {
        'booking': booking,
    })


@login_required
def complete_payment(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    if request.user != booking.user:
        messages.error(request, "You are not allowed to complete this payment.")
        return redirect('user_dashboard')

    if booking.status != Booking.Status.COMPLETED:
        messages.error(request, "Payment can only be completed after service is completed.")
        return redirect('user_dashboard')

    try:
        payment = booking.payment
        if payment.status == Payment.Status.COMPLETED:
            messages.info(request, "Payment has already been completed for this booking.")
            return redirect('user_dashboard')
    except Payment.DoesNotExist:
        payment = Payment.objects.create(
            booking=booking,
            amount=booking.final_price,
            status=Payment.Status.PENDING,
        )

    if request.method == 'POST':
        payment.status = Payment.Status.COMPLETED
        payment.save()
        messages.success(request, "Payment completed successfully!")
        return redirect('user_dashboard')

    return render(request, 'bookings/complete_payment.html', {
        'booking': booking,
        'payment': payment,
    })