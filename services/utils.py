from .models import Service
from bookings.models import Booking

def get_recommended_services(user):
    """
    Simple recommendation logic:
    1. Look at user's past bookings to find their most booked category.
    2. Recommend active services in that category that they haven't booked yet.
    3. If no past bookings, recommend random active services.
    """
    if not user.is_authenticated or user.role != 'USER':
        return Service.objects.filter(is_active=True).order_by('?')[:4]

    past_bookings = Booking.objects.filter(user=user)
    
    if past_bookings.exists():
        # Get category of most recent booking
        last_booked_category = past_bookings.latest('created_at').service.category
        
        if last_booked_category:
            recommended = Service.objects.filter(
                is_active=True, 
                category=last_booked_category
            ).exclude(
                id__in=past_bookings.values_list('service_id', flat=True)
            ).order_by('?')[:4]
            
            if recommended.exists():
                return recommended
                
    # Fallback to random active services
    return Service.objects.filter(is_active=True).order_by('?')[:4]
