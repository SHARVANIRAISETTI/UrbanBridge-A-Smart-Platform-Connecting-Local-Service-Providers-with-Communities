from django.test import TestCase
from accounts.models import User, ArtisanProfile
from .models import Category, Service, ServiceBundle, Wishlist

class ServicesTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='user1', role=User.Role.USER)
        self.artisan_user = User.objects.create_user(username='artisan1', role=User.Role.ARTISAN)
        self.artisan_profile = ArtisanProfile.objects.create(user=self.artisan_user)
        
        self.category = Category.objects.create(name='Plumbing')
        self.service1 = Service.objects.create(
            artisan=self.artisan_profile,
            category=self.category,
            name='Fix Leak',
            description='Fix a leaky pipe.',
            price=50.00
        )
        self.service2 = Service.objects.create(
            artisan=self.artisan_profile,
            category=self.category,
            name='Install Sink',
            description='Install a new sink.',
            price=150.00
        )

    def test_service_bundle_creation(self):
        """Test Service Bundle fixed pricing logic and M2M relationships."""
        bundle = ServiceBundle.objects.create(
            artisan=self.artisan_profile,
            name='Bathroom Renovation Basic',
            description='Fix leak and install sink.',
            price=180.00 # Discounted from 200
        )
        bundle.services.add(self.service1, self.service2)
        
        self.assertEqual(bundle.services.count(), 2)
        self.assertEqual(bundle.price, 180.00)

    def test_wishlist_logic(self):
        """Test wishlist relationships for services and artisans."""
        wishlist = Wishlist.objects.create(user=self.user)
        wishlist.services.add(self.service1)
        wishlist.artisans.add(self.artisan_profile)
        
        self.assertIn(self.service1, wishlist.services.all())
        self.assertIn(self.artisan_profile, wishlist.artisans.all())
