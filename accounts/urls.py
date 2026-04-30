from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('dashboard/', views.dashboard_redirect, name='dashboard_redirect'),
    path('dashboard/user/', views.user_dashboard, name='user_dashboard'),
    path('dashboard/artisan/', views.artisan_dashboard, name='artisan_dashboard'),
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/admin/refund/<int:refund_id>/', views.refund_detail, name='refund_detail'),
    path('dashboard/admin/artisan/<int:artisan_id>/toggle-verify/', views.toggle_artisan_verification, name='toggle_artisan_verification'),
    path('register/', views.register_view, name='register'),
    path('verify-otp/', views.verify_otp, name='verify_otp'),
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('api/chart-data/', views.ArtisanChartDataView.as_view(), name='chart_data'),
    path('dashboard/artisan/edit/', views.edit_artisan_profile, name='edit_artisan_profile'),
    path('dashboard/artisan/add-image/', views.add_portfolio_image, name='add_portfolio_image'),
    path('dashboard/artisan/delete-image/<int:image_id>/', views.delete_portfolio_image, name='delete_portfolio_image'),
]
