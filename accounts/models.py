from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings

class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = 'ADMIN', 'Admin'
        USER = 'USER', 'User'
        ARTISAN = 'ARTISAN', 'Artisan'
    
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.USER)
    is_verified = models.BooleanField(default=False)
    otp = models.CharField(max_length=6, blank=True, null=True)

class ArtisanProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='artisan_profile')
    is_verified = models.BooleanField(default=False)
    base_rate = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    location_coords = models.CharField(max_length=255, blank=True, null=True, help_text="Lat,Lng coordinates")
    location_address = models.CharField(max_length=255, blank=True, null=True, help_text="Full address")
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True, help_text="Profile picture")
    dynamic_pricing = models.BooleanField(default=False)
    subscription_tier = models.CharField(max_length=50, default='Free')
    
    @property
    def picture_url(self):
        if self.profile_picture:
            return self.profile_picture.url
        return 'https://images.unsplash.com/photo-1494790108377-be9c29b29330?auto=format&fit=crop&w=400&q=80'

    def __str__(self):
        return f"{self.user.username} - Artisan Profile"

class PortfolioImage(models.Model):
    artisan = models.ForeignKey(ArtisanProfile, on_delete=models.CASCADE, related_name='portfolio_images')
    image = models.ImageField(upload_to='portfolios/')
    caption = models.CharField(max_length=255, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image for {self.artisan.user.username}"

class Referral(models.Model):
    referrer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='referrals_made')
    referred_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='referred_by')
    reward_claimed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.referrer.username} referred {self.referred_user.username}"

class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=255)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Notification for {self.user.username}: {self.title}"

    class Meta:
        ordering = ['-created_at']
