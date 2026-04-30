from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, ArtisanProfile, Referral

class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'role', 'is_staff')
    fieldsets = UserAdmin.fieldsets + (
        ('Role Info', {'fields': ('role',)}),
    )

@admin.register(ArtisanProfile)
class ArtisanProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'is_verified', 'base_rate', 'subscription_tier')
    list_filter = ('is_verified', 'subscription_tier')
    search_fields = ('user__username', 'user__email')

admin.site.register(User, CustomUserAdmin)
admin.site.register(Referral)
