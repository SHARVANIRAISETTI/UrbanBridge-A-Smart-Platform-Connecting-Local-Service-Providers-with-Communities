from django.test import TestCase, Client, override_settings
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from .models import User, ArtisanProfile, PortfolioImage

class AccountsTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin_user = User.objects.create_user(username='admin1', password='password', role=User.Role.ADMIN)
        self.artisan_user = User.objects.create_user(username='artisan1', password='password', role=User.Role.ARTISAN)
        self.regular_user = User.objects.create_user(username='user1', password='password', role=User.Role.USER)
        
        self.artisan_profile = ArtisanProfile.objects.create(user=self.artisan_user)

    def test_role_based_redirect(self):
        """Test that users are redirected to their specific dashboards."""
        self.client.login(username='user1', password='password')
        response = self.client.get(reverse('dashboard_redirect'))
        self.assertRedirects(response, reverse('user_dashboard'))

        self.client.login(username='artisan1', password='password')
        response = self.client.get(reverse('dashboard_redirect'))
        self.assertRedirects(response, reverse('artisan_dashboard'))

        self.client.login(username='admin1', password='password')
        response = self.client.get(reverse('dashboard_redirect'))
        self.assertRedirects(response, reverse('admin_dashboard'))

    def test_admin_verification_workflow(self):
        """Test that only admins can change verification status easily (logic test)."""
        # In a real view test, you'd test the admin panel POST request
        self.assertFalse(self.artisan_profile.is_verified)
        self.artisan_profile.is_verified = True
        self.artisan_profile.save()
        self.assertTrue(ArtisanProfile.objects.get(id=self.artisan_profile.id).is_verified)

    @override_settings(OTP_VERIFICATION_ENABLED=True)
    def test_unverified_user_redirects_to_verify(self):
        """Unverified active users should be redirected to OTP verification on login."""
        user = User.objects.create_user(username='verify_me', password='password', role=User.Role.USER, is_verified=False)
        user.is_active = True
        user.save()

        response = self.client.post(reverse('login'), {'username': 'verify_me', 'password': 'password'})
        self.assertRedirects(response, reverse('verify_otp'))
        self.assertEqual(self.client.session.get('pending_user_id'), user.id)

    def test_portfolio_image_upload(self):
        """Test portfolio image creation and saving to media."""
        image = SimpleUploadedFile("test_image.jpg", b"file_content", content_type="image/jpeg")
        portfolio_img = PortfolioImage.objects.create(artisan=self.artisan_profile, image=image, caption="Test Caption")
        
        self.assertEqual(portfolio_img.artisan, self.artisan_profile)
        self.assertTrue(portfolio_img.image.name.startswith('portfolios/test_image'))
        self.assertEqual(portfolio_img.caption, "Test Caption")
