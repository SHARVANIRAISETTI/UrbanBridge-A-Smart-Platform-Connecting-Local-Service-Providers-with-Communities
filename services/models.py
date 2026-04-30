from django.db import models
from accounts.models import ArtisanProfile
from django.conf import settings

class Category(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True, help_text="FontAwesome icon class")
    color = models.CharField(max_length=7, default='#3b82f6', help_text="Hex color code")
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class Service(models.Model):
    artisan = models.ForeignKey(ArtisanProfile, on_delete=models.CASCADE, related_name='services')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='services')
    name = models.CharField(max_length=255)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class ServiceBundle(models.Model):
    artisan = models.ForeignKey(ArtisanProfile, on_delete=models.CASCADE, related_name='bundles')
    name = models.CharField(max_length=255)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2, help_text="Fixed bundle price (overrides discount)", blank=True, null=True)
    discount_percentage = models.PositiveIntegerField(default=0, help_text="Percentage discount applied to total service cost if fixed price is not set")
    services = models.ManyToManyField(Service, related_name='bundles')
    is_active = models.BooleanField(default=True)

    @property
    def calculated_price(self):
        if self.price:
            return self.price
        total = sum(service.price for service in self.services.all())
        if self.discount_percentage > 0:
            discount = total * (self.discount_percentage / 100)
            return round(total - discount, 2)
        return total

    def __str__(self):
        return self.name

class Wishlist(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='wishlist')
    artisans = models.ManyToManyField(ArtisanProfile, blank=True, related_name='wishlisted_by')
    services = models.ManyToManyField(Service, blank=True, related_name='wishlisted_by')

    def __str__(self):
        return f"Wishlist for {self.user.username}"
