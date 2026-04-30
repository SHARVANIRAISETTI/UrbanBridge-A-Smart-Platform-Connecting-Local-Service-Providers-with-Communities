import json
from django.http import JsonResponse, HttpResponseForbidden
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from bookings.models import Booking
from .models import Message

@login_required
def chat_room(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    if request.user != booking.user and request.user != booking.artisan.user:
        return render(request, '403.html')

    messages = booking.messages.select_related('sender').all()
    return render(request, 'communications/chat_room.html', {
        'booking': booking,
        'messages': messages,
    })

@login_required
def send_chat_message(request, booking_id):
    if request.method != 'POST':
        return JsonResponse({'error': 'Only POST allowed.'}, status=405)

    booking = get_object_or_404(Booking, id=booking_id)
    if request.user != booking.user and request.user != booking.artisan.user:
        return HttpResponseForbidden()

    try:
        payload = json.loads(request.body.decode('utf-8'))
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON.'}, status=400)

    message_text = payload.get('message', '').strip()
    if not message_text:
        return JsonResponse({'error': 'Message cannot be blank.'}, status=400)

    message = Message.objects.create(
        booking=booking,
        sender=request.user,
        content=message_text
    )

    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        f'chat_{booking_id}',
        {
            'type': 'chat_message',
            'message': message.content,
            'sender': request.user.username,
        }
    )

    return JsonResponse({
        'status': 'success',
        'message': message.content,
        'sender': request.user.username,
        'timestamp': message.timestamp.isoformat(),
    })
