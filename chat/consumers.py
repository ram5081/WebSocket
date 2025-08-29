# chat/consumers.py
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import Message
from django.contrib.auth.models import User

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_group_name = "chat_room"

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()
        print("✅ WebSocket Connected:", self.channel_name)

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
        print("❌ WebSocket Disconnected:", self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        message = data['message']
        username = data['username']
        user = self.scope["user"]

       # print("📩 Received:", message)
        # Save to DB
        if user.is_authenticated:
            await database_sync_to_async(Message.objects.create)(
                user=user,
                content=message
            )

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message': message,
                'username': username
            }
        )

    async def chat_message(self, event):
        message = event['message']
        username = event['username']

        #print("📤 Sending:", message)

        await self.send(text_data=json.dumps({
            'message': message,
            'username': username
        }))

  # DB methods (sync → async wrapper)
    @database_sync_to_async
    def save_message(self, username, content):
        user = User.objects.get(username=username)
        return Message.objects.create(user=user, content=content)

    @database_sync_to_async
    def get_last_messages(self):
        messages = Message.objects.order_by('-timestamp')[:20]  # last 20 messages
        return [{'username': m.user.username, 'content': m.content} for m in messages[::-1]]