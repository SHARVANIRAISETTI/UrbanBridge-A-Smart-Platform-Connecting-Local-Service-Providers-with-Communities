from django.urls import path
from . import views

urlpatterns = [
    path('', views.ServiceListView.as_view(), name='service_list'),
    path('<int:pk>/', views.ServiceDetailView.as_view(), name='service_detail'),
    path('artisan/', views.ArtisanServiceListView.as_view(), name='artisan_service_list'),
    path('artisan/create/', views.ServiceCreateView.as_view(), name='service_create'),
    path('artisan/<int:pk>/update/', views.ServiceUpdateView.as_view(), name='service_update'),
    path('artisan/<int:pk>/delete/', views.ServiceDeleteView.as_view(), name='service_delete'),
    path('<int:service_id>/wishlist/toggle/', views.toggle_wishlist_service, name='toggle_wishlist_service'),
]
