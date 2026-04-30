from django.test import TransactionTestCase
from channels.testing import WebsocketCommunicator
from urbanbridge.asgi import application
from django.contrib.auth import get_user_model

User = get_user_model()

class NotificationConsumerTest(TransactionTestCase):
    async def test_websocket_consumer(self):
        user = await User.objects.acreate(username="testuser_ws", password="password123")
        
        communicator = WebsocketCommunicator(application, "/ws/notifications/")
        communicator.scope["user"] = user

        connected, subprotocol = await communicator.connect()
        self.assertTrue(connected)

        from channels.layers import get_channel_layer
        channel_layer = get_channel_layer()
        await channel_layer.group_send(
            f"user_{user.id}",
            {
                "type": "notification_message",
                "title": "Test",
                "message": "Hello"
            }
        )

        response = await communicator.receive_json_from()
        self.assertEqual(response["type"], "NOTIFICATION")
        self.assertEqual(response["payload"]["title"], "Test")
        self.assertEqual(response["payload"]["body"], "Hello")

        await communicator.disconnect()
