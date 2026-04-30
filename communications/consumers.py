import json
from channels.generic.websocket import AsyncWebsocketConsumer
from .models import Message
from bookings.models import Booking, Tracking
from asgiref.sync import sync_to_async

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.booking_id = self.scope['url_route']['kwargs']['booking_id']
        self.room_group_name = f'chat_{self.booking_id}'

        # Check if user is part of the booking
        user = self.scope["user"]
        if user.is_anonymous:
            await self.close()
            return

        booking = await sync_to_async(Booking.objects.get)(id=self.booking_id)
        if booking.user != user and booking.artisan.user != user:
            await self.close()
            return

        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    # Receive message from WebSocket
    async def receive(self, text_data):
        text_data_json = json.loads(text_data)
        message = text_data_json['message']

        user = self.scope["user"]
        # Save message to database
        await sync_to_async(Message.objects.create)(
            booking_id=self.booking_id,
            sender=user,
            content=message
        )

        # Send message to room group
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message': message,
                'sender': user.username
            }
        )

    # Receive message from room group
    async def chat_message(self, event):
        message = event['message']
        sender = event['sender']

        # Send message to WebSocket
        await self.send(text_data=json.dumps({
            'message': message,
            'sender': sender
        }))

class NotificationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        if self.scope["user"].is_anonymous:
            await self.close()
        else:
            self.group_name = f"user_{self.scope['user'].id}"
            
            # Join room group
            await self.channel_layer.group_add(
                self.group_name,
                self.channel_name
            )
            await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, 'group_name'):
            # Leave room group
            await self.channel_layer.group_discard(
                self.group_name,
                self.channel_name
            )

    # Receive message from room group
    async def notification_message(self, event):
        message = event['message']
        title = event.get('title', 'Notification')

        # Send message to WebSocket
        await self.send(text_data=json.dumps({
            'type': 'NOTIFICATION',
            'payload': {
                'title': title,
                'body': message
            }
        }))

class UrbanBridgeConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user = self.scope["user"]
        if self.user.is_anonymous:
            await self.close()
            return

        self.user_group_name = f"user_{self.user.id}"

        await self.channel_layer.group_add(
            self.user_group_name,
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.user_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        data = json.loads(text_data)
        event_type = data.get('type')
        booking_id = data.get('booking_id')

        if event_type == 'LOCATION_UPDATE' and booking_id:
            lat = data.get('lat')
            lng = data.get('lng')
            if lat is None or lng is None:
                return

            try:
                booking = await sync_to_async(Booking.objects.select_related('artisan__user', 'user').get)(id=booking_id)
            except Booking.DoesNotExist:
                return

            if booking.artisan.user != self.user:
                return

            await sync_to_async(Tracking.objects.update_or_create)(
                booking=booking,
                defaults={'current_location': f"{lat},{lng}"}
            )

            await self.channel_layer.group_send(
                f"user_{booking.user.id}",
                {
                    'type': 'location_update',
                    'payload': {
                        'booking_id': booking.id,
                        'artisan_id': booking.artisan.id,
                        'lat': lat,
                        'lng': lng
                    }
                }
            )
            return

        message = data.get('message')
        recipient_id = data.get('recipient_id')

        if message and recipient_id:
            if booking_id:
                try:
                    booking = await sync_to_async(Booking.objects.get)(id=booking_id)
                    if booking.user != self.user and booking.artisan.user != self.user:
                        return
                except Booking.DoesNotExist:
                    return

            await sync_to_async(Message.objects.create)(
                booking_id=booking_id,
                sender=self.user,
                content=message
            )

            await self.channel_layer.group_send(
                f"user_{recipient_id}",
                {
                    'type': 'chat_message',
                    'message': message,
                    'sender': self.user.username,
                    'booking_id': booking_id
                }
            )

            await self.send(text_data=json.dumps({
                'type': 'CHAT',
                'message': message,
                'sender': self.user.username,
                'booking_id': booking_id
            }))

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            'type': 'CHAT',
            'message': event['message'],
            'sender': event['sender'],
            'booking_id': event.get('booking_id')
        }))

    async def location_update(self, event):
        await self.send(text_data=json.dumps({
            'type': 'LOCATION_UPDATE',
            'payload': event.get('payload', {})
        }))

    async def send_notification(self, event):
        await self.send(text_data=json.dumps({
            'type': 'NOTIFICATION',
            'payload': event.get('payload', {})
        }))
