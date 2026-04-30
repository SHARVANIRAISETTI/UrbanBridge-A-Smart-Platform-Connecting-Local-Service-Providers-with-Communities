from django.contrib import admin
from .models import Category, Service, ServiceBundle, Wishlist

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'artisan', 'price', 'is_active')
    list_filter = ('category', 'is_active')
    search_fields = ('name', 'artisan__user__username')

admin.site.register(Category)
admin.site.register(ServiceBundle)
admin.site.register(Wishlist)
