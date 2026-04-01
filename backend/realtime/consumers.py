import json

from channels.generic.websocket import AsyncWebsocketConsumer
from asgiref.sync import sync_to_async

from ai_chat.services import handle_message


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.lead_id = self.scope["url_route"]["kwargs"]["lead_id"]
        self.room_group_name = f"chat_{self.lead_id}"
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        message = data.get("message", "")
        await self.send(text_data=json.dumps({"type": "typing", "is_typing": True}))
        payload = await sync_to_async(handle_message)(message=message, lead_id=self.lead_id)
        await self.send(
            text_data=json.dumps(
                {
                    "type": "message",
                    "lead_id": self.lead_id,
                    **payload,
                }
            )
        )
        await self.send(text_data=json.dumps({"type": "typing", "is_typing": False}))
