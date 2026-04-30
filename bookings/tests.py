from django.test import TestCase
from django.utils import timezone
from datetime import timedelta
from .tasks import process_payment, send_booking_email
from .models import Booking
from services.models import Category, Service
from accounts.models import User, ArtisanProfile
from django.core.exceptions import ValidationError

class CeleryTasksTest(TestCase):
    def test_process_payment_eager(self):
        # With CELERY_TASK_ALWAYS_EAGER=True, this runs synchronously
        result = process_payment.delay(1, "100.00")
        self.assertTrue(result.successful())
        self.assertTrue(result.result)

    def test_send_booking_email_eager(self):
        result = send_booking_email.delay(1, "confirmation")
        self.assertTrue(result.successful())
        self.assertTrue(result.result)

class BookingModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='customer', password='password', role=User.Role.USER)
        self.artisan_user = User.objects.create_user(username='artisan', password='password', role=User.Role.ARTISAN)
        self.artisan_profile = ArtisanProfile.objects.create(user=self.artisan_user, is_verified=True)
        self.category = Category.objects.create(name='Plumbing')
        self.service = Service.objects.create(
            artisan=self.artisan_profile,
            category=self.category,
            name='Pipe Rescue',
            description='Emergency plumbing service',
            price=120.00
        )

    def test_booking_overlap_is_prevented(self):
        now = timezone.now() + timedelta(days=1)
        booking_a = Booking.objects.create(
            user=self.user,
            artisan=self.artisan_profile,
            service=self.service,
            start_time=now,
            end_time=now + timedelta(hours=2),
            location='123 Main St',
            status=Booking.Status.PENDING
        )

        booking_b = Booking(
            user=self.user,
            artisan=self.artisan_profile,
            service=self.service,
            start_time=now + timedelta(hours=1),
            end_time=now + timedelta(hours=3),
            location='123 Main St',
            status=Booking.Status.PENDING
        )

        with self.assertRaises(ValidationError):
            booking_b.clean()
