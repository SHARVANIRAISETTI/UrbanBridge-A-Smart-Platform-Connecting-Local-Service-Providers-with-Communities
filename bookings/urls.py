from django.urls import path
from . import views

urlpatterns = [
    path('request/<int:service_id>/', views.BookingCreateView.as_view(), name='booking_create'),
    path('artisan/', views.ArtisanBookingListView.as_view(), name='artisan_booking_list'),
    path('artisan/<int:pk>/update/', views.BookingUpdateView.as_view(), name='booking_update'),
    path('<int:pk>/cancel/', views.BookingCancelView.as_view(), name='booking_cancel'),
    path('review/<int:booking_id>/', views.submit_review, name='submit_review'),
    path('invoice/<int:booking_id>/', views.generate_invoice, name='generate_invoice'),
    path('invoice/<int:booking_id>/preview/', views.invoice_preview, name='invoice_preview'),
    path('payment/<int:booking_id>/complete/', views.complete_payment, name='complete_payment'),
    path('api/artisan/<int:artisan_id>/busy-slots/', views.artisan_busy_slots, name='api_busy_slots'),
]
