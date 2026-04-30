from django.db.models import Q
from accounts.models import Notification
from communications.models import Message

def notifications_processor(request):
    if request.user.is_authenticated:
        unread_notifications = Notification.objects.filter(user=request.user, is_read=False).count()
        unread_messages = Message.objects.filter(
            Q(booking__user=request.user) | Q(booking__artisan__user=request.user),
            is_read=False
        ).count()
        return {
            'unread_notifications': unread_notifications,
            'unread_messages': unread_messages,
        }
    return {}