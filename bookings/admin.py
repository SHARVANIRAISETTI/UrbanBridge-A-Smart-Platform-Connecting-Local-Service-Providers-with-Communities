from django.contrib import admin
from .models import Booking, Review, Payment

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'artisan', 'start_time', 'status', 'urgency_tag')
    list_filter = ('status', 'urgency_tag', 'start_time')
    search_fields = ('user__username', 'artisan__user__username')

admin.site.register(Review)
admin.site.register(Payment)
