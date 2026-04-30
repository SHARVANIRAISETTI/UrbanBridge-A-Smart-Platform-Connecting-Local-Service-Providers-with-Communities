import json

from django.conf import settings
from django.db.models import Q, Avg
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse, reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from .models import Service, ServiceBundle, Category, Wishlist
from .forms import ServiceForm, ServiceBundleForm
from accounts.models import User, ArtisanProfile
from bookings.models import Booking, Review

class ArtisanRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.role == User.Role.ARTISAN

class ServiceListView(ListView):
    model = Service
    template_name = 'services/service_list.html'
    context_object_name = 'services'
    
    def get_queryset(self):
        queryset = Service.objects.filter(is_active=True)
        search_query = self.request.GET.get('search', '')
        category_query = self.request.GET.get('category', '')
        location_query = self.request.GET.get('location', '')
        min_price = self.request.GET.get('min_price')
        max_price = self.request.GET.get('max_price')
        rating_filter = self.request.GET.get('rating')
        
        # Annotate with average rating for filtering
        queryset = queryset.annotate(avg_rating=Avg('bookings__review__rating'))

        if search_query:
            queryset = queryset.filter(
                Q(name__icontains=search_query) | 
                Q(description__icontains=search_query) |
                Q(artisan__user__username__icontains=search_query)
            )
        if category_query:
            queryset = queryset.filter(category__id=category_query)
        if location_query:
            queryset = queryset.filter(
                Q(artisan__location_address__icontains=location_query) |
                Q(artisan__location_coords__icontains=location_query)
            )
        if min_price:
            try:
                queryset = queryset.filter(price__gte=float(min_price))
            except ValueError:
                pass
        if max_price:
            try:
                queryset = queryset.filter(price__lte=float(max_price))
            except ValueError:
                pass
        if rating_filter:
            try:
                queryset = queryset.filter(avg_rating__gte=float(rating_filter))
            except ValueError:
                pass
            
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        map_artisans = []
        for service in self.object_list:
            artisan = service.artisan
            if not artisan or not artisan.location_coords:
                continue
            lat_lng = artisan.location_coords.split(',') if artisan.location_coords else ['', '']
            if not lat_lng[0] or not lat_lng[1]:
                continue
            map_artisans.append({
                'name': artisan.user.username,
                'service_name': service.name,
                'service_url': self.request.build_absolute_uri(reverse('service_detail', args=(service.id,))),
                'location_address': artisan.location_address or '',
                'rating': 4.8,
                'lat': float(lat_lng[0]),
                'lng': float(lat_lng[1]),
                'profile_picture_url': artisan.picture_url,
            })
        context['service_count'] = self.object_list.count()
        context['map_artisans_json'] = json.dumps(map_artisans)
        context['google_maps_api_key'] = settings.GOOGLE_MAPS_API_KEY
        
        if self.request.user.is_authenticated:
            try:
                from .models import Wishlist
                wishlist = Wishlist.objects.get(user=self.request.user)
                context['wishlist_services'] = wishlist.services.all()
            except Wishlist.DoesNotExist:
                context['wishlist_services'] = []
        else:
            context['wishlist_services'] = []
            
        return context

class ServiceDetailView(DetailView):
    model = Service
    template_name = 'services/service_detail.html'
    context_object_name = 'service'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.user.is_authenticated:
            try:
                from .models import Wishlist
                wishlist = Wishlist.objects.get(user=self.request.user)
                context['in_wishlist'] = self.object in wishlist.services.all()
            except Wishlist.DoesNotExist:
                context['in_wishlist'] = False
        else:
            context['in_wishlist'] = False
        context['google_maps_api_key'] = settings.GOOGLE_MAPS_API_KEY
        context['reviews'] = Review.objects.filter(booking__service=self.object).select_related('booking__user')
        context['eligible_review_booking'] = None
        if self.request.user.is_authenticated:
            context['eligible_review_booking'] = Booking.objects.filter(
                service=self.object,
                user=self.request.user,
                status=Booking.Status.COMPLETED,
                review__isnull=True
            ).first()
        return context

class ArtisanServiceListView(LoginRequiredMixin, ArtisanRequiredMixin, ListView):
    model = Service
    template_name = 'services/artisan_service_list.html'
    context_object_name = 'services'

    def get_queryset(self):
        return Service.objects.filter(artisan__user=self.request.user)

class ServiceCreateView(LoginRequiredMixin, ArtisanRequiredMixin, CreateView):
    model = Service
    form_class = ServiceForm
    template_name = 'services/service_form.html'
    success_url = reverse_lazy('artisan_service_list')

    def form_valid(self, form):
        form.instance.artisan = self.request.user.artisan_profile
        messages.success(self.request, "Service created successfully.")
        return super().form_valid(form)

class ServiceUpdateView(LoginRequiredMixin, ArtisanRequiredMixin, UpdateView):
    model = Service
    form_class = ServiceForm
    template_name = 'services/service_form.html'
    success_url = reverse_lazy('artisan_service_list')

    def get_queryset(self):
        return Service.objects.filter(artisan__user=self.request.user)
    
    def form_valid(self, form):
        messages.success(self.request, "Service updated successfully.")
        return super().form_valid(form)

class ServiceDeleteView(LoginRequiredMixin, ArtisanRequiredMixin, DeleteView):
    model = Service
    template_name = 'services/service_confirm_delete.html'
    success_url = reverse_lazy('artisan_service_list')

    def get_queryset(self):
        return Service.objects.filter(artisan__user=self.request.user)

@login_required
@require_POST
def toggle_wishlist_service(request, service_id):
    service = get_object_or_404(Service, id=service_id)
    wishlist, created = Wishlist.objects.get_or_create(user=request.user)
    
    if service in wishlist.services.all():
        wishlist.services.remove(service)
        added = False
    else:
        wishlist.services.add(service)
        added = True
        
    return JsonResponse({'status': 'success', 'added': added})
