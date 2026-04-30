import math
from decimal import Decimal
from datetime import timedelta

from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from django.utils import timezone
from accounts.models import ArtisanProfile
from services.models import Service, ServiceBundle

class Booking(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        ACCEPTED = 'ACCEPTED', 'Accepted'
        COMPLETED = 'COMPLETED', 'Completed'
        CANCELLED = 'CANCELLED', 'Cancelled'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='bookings')
    artisan = models.ForeignKey(ArtisanProfile, on_delete=models.CASCADE, related_name='bookings')
    service = models.ForeignKey(Service, on_delete=models.SET_NULL, null=True, blank=True, related_name='bookings')
    bundle = models.ForeignKey(ServiceBundle, on_delete=models.SET_NULL, null=True, blank=True, related_name='bookings')
    
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    location = models.CharField(max_length=255)
    final_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    cancellation_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    cancelled_at = models.DateTimeField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    urgency_tag = models.BooleanField(default=False)
    waitlist = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def _haversine_distance(self, origin_lat, origin_lng, dest_lat, dest_lng):
        radius_km = 6371
        dlat = math.radians(dest_lat - origin_lat)
        dlng = math.radians(dest_lng - origin_lng)
        a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(origin_lat)) * math.cos(math.radians(dest_lat)) * math.sin(dlng / 2) ** 2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        return radius_km * c

    def calculate_dynamic_price(self):
        base_price = self.service.price if self.service else self.bundle.price if self.bundle else self.artisan.base_rate
        pending_count = Booking.objects.filter(artisan=self.artisan, status=self.Status.PENDING).count()
        demand_multiplier = Decimal('1.0') + (Decimal(pending_count) // Decimal('5')) * Decimal('0.1')

        distance_surcharge = Decimal('0.00')
        if self.location and self.artisan.location_coords:
            try:
                api_key = getattr(settings, 'GOOGLE_MAPS_API_KEY', '')
                origin = self.location
                destination = self.artisan.location_coords
                if api_key:
                    try:
                        import requests
                        url = f"https://maps.googleapis.com/maps/api/distancematrix/json?origins={origin}&destinations={destination}&key={api_key}"
                        response = requests.get(url)
                        data = response.json()
                        if data.get('status') == 'OK' and data['rows'][0]['elements'][0].get('status') == 'OK':
                            distance_m = Decimal(data['rows'][0]['elements'][0]['distance']['value']) / Decimal('1000')
                            distance_surcharge = distance_m * Decimal('0.5')
                    except ImportError:
                        pass
                    except Exception:
                        pass

                if distance_surcharge == Decimal('0.00') and ',' in self.location:
                    try:
                        origin_lat, origin_lng = [float(coord.strip()) for coord in self.location.split(',')[:2]]
                        dest_lat, dest_lng = [float(coord.strip()) for coord in self.artisan.location_coords.split(',')[:2]]
                        distance_km = Decimal(str(self._haversine_distance(origin_lat, origin_lng, dest_lat, dest_lng)))
                        distance_surcharge = distance_km * Decimal('0.5')
                    except Exception:
                        pass
            except Exception:
                pass

        final_price = (Decimal(str(base_price)) * demand_multiplier) + distance_surcharge
        return final_price.quantize(Decimal('0.01'))

    def apply_cancellation_fee(self):
        if self.start_time and timezone.now() + timedelta(hours=2) >= self.start_time and self.final_price:
            self.cancellation_fee = (Decimal(self.final_price) * Decimal('0.2')).quantize(Decimal('0.01'))
        else:
            self.cancellation_fee = Decimal('0.00')
        return self.cancellation_fee

    def request_refund(self, reason='Cancellation request submitted'):
        refund_amount = Decimal(self.final_price) - self.cancellation_fee
        refund_amount = refund_amount.quantize(Decimal('0.01')) if refund_amount > 0 else Decimal('0.00')
        refund, created = Refund.objects.get_or_create(
            booking=self,
            defaults={
                'amount': refund_amount,
                'reason': reason,
                'status': Refund.Status.PENDING,
            }
        )
        if not created:
            refund.amount = refund_amount
            refund.reason = reason
            refund.status = Refund.Status.PENDING
            refund.save()
        return refund

    def cancel_booking(self, reason='User cancelled booking'):
        self.status = self.Status.CANCELLED
        self.cancelled_at = timezone.now()
        self.apply_cancellation_fee()
        self.save()
        return self.request_refund(reason)

    def clean(self):
        # Validate that end_time is after start_time
        if self.start_time and self.end_time and self.start_time >= self.end_time:
            raise ValidationError("End time must be after start time.")
            
        # Conflict detection: prevent overlapping bookings for the same artisan
        if self.artisan_id and self.start_time and self.end_time and self.status in [self.Status.PENDING, self.Status.ACCEPTED]:
            overlapping_bookings = Booking.objects.filter(
                artisan=self.artisan,
                status__in=[self.Status.PENDING, self.Status.ACCEPTED],
                start_time__lt=self.end_time,
                end_time__gt=self.start_time
            ).exclude(pk=self.pk)
            
            if overlapping_bookings.exists():
                raise ValidationError("This booking overlaps with an existing booking for the artisan.")

    def __str__(self):
        artisan_name = self.artisan.user.username if self.artisan else "Unknown Artisan"
        return f"Booking {self.id} - {self.user.username} with {artisan_name}"

    @property
    def payment_status(self):
        try:
            return self.payment.status
        except Payment.DoesNotExist:
            return 'Not processed'

class Review(models.Model):
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='review')
    rating = models.PositiveSmallIntegerField(choices=[(i, i) for i in range(1, 6)])
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Review for Booking {self.booking.id} - {self.rating} stars"

class ReviewImage(models.Model):
    review = models.ForeignKey(Review, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='review_images/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image for Review {self.review.booking.id}"

class Payment(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        COMPLETED = 'COMPLETED', 'Completed'
        FAILED = 'FAILED', 'Failed'
        REFUNDED = 'REFUNDED', 'Refunded'

    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='payment')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment for Booking {self.booking.id} - {self.amount}"

class Tracking(models.Model):
    class Status(models.TextChoices):
        EN_ROUTE = 'EN_ROUTE', 'En Route'
        ARRIVED = 'ARRIVED', 'Arrived'
        STARTED = 'STARTED', 'Started'
        COMPLETED = 'COMPLETED', 'Completed'

    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='tracking')
    current_location = models.CharField(max_length=255, blank=True, null=True)  # Lat,Lng
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.EN_ROUTE)
    eta = models.DateTimeField(blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Tracking for Booking {self.booking.id}"

class Waitlist(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='waitlist_entries')
    artisan = models.ForeignKey(ArtisanProfile, on_delete=models.CASCADE, related_name='waitlist')
    service = models.ForeignKey(Service, on_delete=models.SET_NULL, null=True, blank=True)
    preferred_time = models.DateTimeField()
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        artisan_name = self.artisan.user.username if self.artisan else "Unknown Artisan"
        return f"Waitlist: {self.user.username} for {artisan_name}"

class Refund(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        APPROVED = 'APPROVED', 'Approved'
        REJECTED = 'REJECTED', 'Rejected'
        PROCESSED = 'PROCESSED', 'Processed'

    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='refund')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    requested_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"Refund for Booking {self.booking.id} - {self.amount}"
