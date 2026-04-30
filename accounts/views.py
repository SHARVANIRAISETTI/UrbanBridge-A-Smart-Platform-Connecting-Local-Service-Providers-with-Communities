import json
import urllib.error
import urllib.parse
import urllib.request
from datetime import timedelta

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from django.db.models import Avg, Sum
from django.db.models.functions import TruncMonth
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.http import JsonResponse
from django.contrib.auth import login as auth_login
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.views import LoginView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views import View
from .forms import ArtisanProfileForm, PortfolioImageForm, CustomUserCreationForm
from .models import User, ArtisanProfile, PortfolioImage
from .utils import generate_otp
from services.models import Wishlist, Category
from bookings.models import Booking, Refund


def home_view(request):
    categories = Category.objects.filter(is_active=True)
    context = {
        'categories': categories,
    }
    return render(request, 'accounts/home.html', context)

def geocode_address(address):
    if not address:
        return None

    address = address.strip()
    if not address:
        return None

    google_key = getattr(settings, 'GOOGLE_MAPS_API_KEY', None)
    if google_key and google_key != 'YOUR_API_KEY':
        try:
            params = urllib.parse.urlencode({'address': address, 'key': google_key})
            url = f'https://maps.googleapis.com/maps/api/geocode/json?{params}'
            with urllib.request.urlopen(url, timeout=10) as response:
                data = json.loads(response.read().decode())
            if data.get('status') == 'OK' and data.get('results'):
                loc = data['results'][0]['geometry']['location']
                return float(loc['lat']), float(loc['lng'])
        except Exception:
            pass

    try:
        params = urllib.parse.urlencode({'format': 'json', 'q': address, 'limit': 1})
        url = f'https://nominatim.openstreetmap.org/search?{params}'
        request = urllib.request.Request(url, headers={'User-Agent': 'UrbanBridge/1.0'})
        with urllib.request.urlopen(request, timeout=10) as response:
            data = json.loads(response.read().decode())
        if data and 'lat' in data[0] and 'lon' in data[0]:
            return float(data[0]['lat']), float(data[0]['lon'])
    except Exception:
        pass

    return None

@login_required
def dashboard_redirect(request):
    """Redirects to the appropriate dashboard based on user role."""
    if request.user.role == User.Role.ARTISAN:
        return redirect('artisan_dashboard')
    else:
        return redirect('user_dashboard')

from services.utils import get_recommended_services
from services.models import Wishlist, Category

@login_required
def user_dashboard(request):
    if request.user.role not in [User.Role.USER, User.Role.ADMIN] and not request.user.is_superuser:
        messages.error(request, "Access denied.")
        return redirect('dashboard_redirect')
        
    recommended_services = get_recommended_services(request.user)
    wishlist, created = Wishlist.objects.get_or_create(user=request.user)
    wishlist_services = wishlist.services.all()

    categories = Category.objects.all()
    artisan_profiles = ArtisanProfile.objects.filter(is_verified=True, location_coords__isnull=False).select_related('user')
    map_artisans = []
    for artisan in artisan_profiles:
        service = artisan.services.filter(is_active=True).order_by('price').first()
        if not service:
            continue
        rating = Booking.objects.filter(artisan=artisan, review__isnull=False).aggregate(avg_rating=Avg('review__rating'))['avg_rating'] or 4.8
        lat_lng = artisan.location_coords.split(',') if artisan.location_coords else ['', '']
        is_tracking = Booking.objects.filter(artisan=artisan, status=Booking.Status.ACCEPTED).exists()
        map_artisans.append({
            'id': artisan.id,
            'name': artisan.user.username,
            'service_name': service.name,
            'service_url': request.build_absolute_uri(reverse('service_detail', args=(service.id,))),
            'rating': round(rating, 1),
            'lat': float(lat_lng[0]) if lat_lng[0] else 0,
            'lng': float(lat_lng[1]) if len(lat_lng) > 1 and lat_lng[1] else 0,
            'profile_picture_url': artisan.picture_url,
            'is_tracking': is_tracking,
        })
    
    context = {
        'recommended_services': recommended_services,
        'wishlist_services': wishlist_services,
        'categories': categories,
        'map_artisans_json': json.dumps(map_artisans),
        'google_maps_api_key': settings.GOOGLE_MAPS_API_KEY,
        'user_bookings': Booking.objects.filter(user=request.user).select_related('artisan__user', 'service').order_by('-created_at'),
    }
    return render(request, 'accounts/user_dashboard.html', context)

@login_required
def artisan_dashboard(request):
    if request.user.role not in [User.Role.ARTISAN, User.Role.ADMIN] and not request.user.is_superuser:
        messages.error(request, "Access denied. Artisan role required.")
        return redirect('dashboard_redirect')
    
    artisan_profile = request.user.artisan_profile
    bookings = Booking.objects.filter(artisan=artisan_profile).select_related('user', 'service').order_by('-created_at')
    
    context = {
        'bookings': bookings,
        'artisan_profile': artisan_profile,
    }
    return render(request, 'accounts/artisan_dashboard.html', context)

from django.shortcuts import get_object_or_404

@login_required
def admin_dashboard(request):
    if request.user.role != User.Role.ADMIN and not request.user.is_superuser:
        messages.error(request, "Access denied. Admin role required.")
        return redirect('dashboard_redirect')
        
    artisans = ArtisanProfile.objects.select_related('user').order_by('-is_verified', 'user__username')
    refunds = Refund.objects.select_related('booking__user', 'booking__artisan__user').filter(status=Refund.Status.PENDING)
    
    context = {
        'artisans': artisans,
        'refunds': refunds
    }
    return render(request, 'accounts/admin_dashboard.html', context)

@login_required
def toggle_artisan_verification(request, artisan_id):
    if request.user.role != User.Role.ADMIN and not request.user.is_superuser:
        messages.error(request, "Access denied. Admin role required.")
        return redirect('dashboard_redirect')
        
    artisan = get_object_or_404(ArtisanProfile, id=artisan_id)
    artisan.is_verified = not artisan.is_verified
    artisan.save()
    
    status = "verified" if artisan.is_verified else "unverified"
    messages.success(request, f"Artisan {artisan.user.username} is now {status}.")
    return redirect('admin_dashboard')

@login_required
def edit_artisan_profile(request):
    if request.user.role != User.Role.ARTISAN:
        messages.error(request, "Access denied.")
        return redirect('dashboard_redirect')
    
    artisan_profile = request.user.artisan_profile
    if request.method == 'POST':
        form = ArtisanProfileForm(request.POST, instance=artisan_profile)
        if form.is_valid():
            profile = form.save(commit=False)
            if profile.location_address:
                if 'location_address' in form.changed_data or not profile.location_coords:
                    coords = geocode_address(profile.location_address)
                    if coords:
                        profile.location_coords = f'{coords[0]},{coords[1]}'
                    elif not profile.location_coords:
                        messages.warning(request, "Location address saved, but map coordinates could not be retrieved. Please check the address or try again.")
            else:
                profile.location_coords = None
            profile.save()
            messages.success(request, "Profile updated successfully.")
            return redirect('artisan_dashboard')
    else:
        form = ArtisanProfileForm(instance=artisan_profile)
    
    context = {
        'form': form,
        'portfolio_images': artisan_profile.portfolio_images.all(),
    }
    return render(request, 'accounts/edit_artisan_profile.html', context)

@login_required
def add_portfolio_image(request):
    if request.user.role != User.Role.ARTISAN:
        messages.error(request, "Access denied.")
        return redirect('dashboard_redirect')
    
    if request.method == 'POST':
        form = PortfolioImageForm(request.POST, request.FILES)
        if form.is_valid():
            image = form.save(commit=False)
            image.artisan = request.user.artisan_profile
            image.save()
            messages.success(request, "Image added to portfolio.")
            return redirect('edit_artisan_profile')
    else:
        form = PortfolioImageForm()
    
    return render(request, 'accounts/add_portfolio_image.html', {'form': form})

@login_required
def delete_portfolio_image(request, image_id):
    image = get_object_or_404(PortfolioImage, id=image_id)
    if request.user.role != User.Role.ARTISAN or image.artisan.user != request.user:
        messages.error(request, "You are not allowed to delete this image.")
        return redirect('edit_artisan_profile')

    if request.method == 'POST':
        image.delete()
        messages.success(request, "Portfolio image deleted.")
    return redirect('edit_artisan_profile')

@login_required
def refund_detail(request, refund_id):
    if request.user.role != User.Role.ADMIN and not request.user.is_superuser:
        messages.error(request, "Access denied. Admin role required.")
        return redirect('dashboard_redirect')
        
    refund = get_object_or_404(Refund, id=refund_id)
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'approve':
            refund.status = Refund.Status.APPROVED
            refund.processed_at = timezone.now()
            refund.save()
            # Process payment refund logic here
            messages.success(request, f"Refund approved for Booking {refund.booking.id}.")
        elif action == 'reject':
            refund.status = Refund.Status.REJECTED
            refund.processed_at = timezone.now()
            refund.save()
            messages.success(request, f"Refund rejected for Booking {refund.booking.id}.")
    return redirect('admin_dashboard')


class ArtisanChartDataView(LoginRequiredMixin, UserPassesTestMixin, View):
    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.role == User.Role.ARTISAN

    def get(self, request, *args, **kwargs):
        six_months_ago = timezone.now() - timedelta(days=6*30)
        
        # Aggregate completed bookings for this artisan
        bookings = Booking.objects.filter(
            artisan__user=request.user,
            status=Booking.Status.COMPLETED,
            updated_at__gte=six_months_ago
        ).annotate(
            month=TruncMonth('updated_at')
        ).values('month').annotate(
            total_earnings=Sum('payment__amount')
        ).order_by('month')
        
        labels = []
        earnings = []
        
        for b in bookings:
            if b['month']:
                labels.append(b['month'].strftime('%b %Y'))
                earnings.append(float(b['total_earnings'] or 0))
                
        if not labels:
            labels = [timezone.now().strftime('%b %Y')]
            earnings = [0]
            
        data = {
            "labels": labels,
            "earnings": earnings
        }
        return JsonResponse(data)

def register_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = True  # Must be True for Django to allow initial login

            if settings.OTP_VERIFICATION_ENABLED:
                user.is_verified = False
                otp_code = generate_otp()
                user.otp = otp_code
            else:
                user.is_verified = True
                user.otp = None

            user.save()

            # Create artisan profile if role is ARTISAN
            if user.role == User.Role.ARTISAN:
                ArtisanProfile.objects.create(user=user)

            if settings.OTP_VERIFICATION_ENABLED:
                request.session['pending_user_id'] = user.id
                print(f"--- [DEBUG] OTP for {user.username}: {otp_code} ---")
                messages.success(request, "Registration successful! Enter the OTP displayed in the terminal.")
                return redirect('verify_otp')

            auth_login(request, user)
            messages.success(request, "Registration successful! OTP is skipped for local testing.")
            return redirect('dashboard_redirect')
    else:
        form = CustomUserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})


def verify_otp(request):
    if not settings.OTP_VERIFICATION_ENABLED:
        return redirect('dashboard_redirect')

    user_id = request.session.get('pending_user_id')
    if not user_id:
        return redirect('login')

    if request.method == 'POST':
        entered_code = request.POST.get('otp_code')
        try:
            user = User.objects.get(id=user_id)
            if user.otp == entered_code:
                user.is_verified = True
                user.otp = None
                user.save()
                auth_login(request, user)
                return redirect('user_dashboard')
            else:
                messages.error(request, "Wrong OTP code.")
        except User.DoesNotExist:
            return redirect('register')

    return render(request, 'accounts/verify_otp.html')

class CustomLoginView(LoginView):
    template_name = 'accounts/login.html'
    form_class = AuthenticationForm
    redirect_authenticated_user = True
    success_url = reverse_lazy('dashboard_redirect')
    
    def form_valid(self, form):
        user = form.get_user()
        if user.is_verified or not settings.OTP_VERIFICATION_ENABLED:
            return super().form_valid(form)

        self.request.session['pending_user_id'] = user.id
        messages.warning(self.request, "Your account is not verified yet. Please enter the OTP.")
        return redirect('verify_otp')
