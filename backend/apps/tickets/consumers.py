from channels.generic.websocket import AsyncJsonWebsocketConsumer
from channels.db import database_sync_to_async
import json


class TicketConsumer(AsyncJsonWebsocketConsumer):
    """
    WebSocket consumer for real-time ticket updates.
    """
    
    async def connect(self):
        self.user = self.scope['user']
        
        if not self.user.is_authenticated:
            await self.close()
            return
        
        # Join user's personal room
        self.user_room = f'user_{self.user.id}'
        await self.channel_layer.group_add(
            self.user_room,
            self.channel_name
        )
        
        # Join location room for agents/managers
        if self.user.role in ['AGENT', 'MANAGER', 'ADMIN']:
            self.location_room = f'location_{self.user.location}'
            await self.channel_layer.group_add(
                self.location_room,
                self.channel_name
            )
        
        await self.accept()
    
    async def disconnect(self, close_code):
        # Leave rooms
        await self.channel_layer.group_discard(
            self.user_room,
            self.channel_name
        )
        
        if hasattr(self, 'location_room'):
            await self.channel_layer.group_discard(
                self.location_room,
                self.channel_name
            )
    
    async def receive_json(self, content):
        """
        Handle messages from WebSocket.
        """
        message_type = content.get('type')
        
        if message_type == 'ping':
            await self.send_json({'type': 'pong'})
    
    async def ticket_created(self, event):
        """Send ticket creation notification."""
        await self.send_json(event)
    
    async def ticket_updated(self, event):
        """Send ticket update notification."""
        await self.send_json(event)
    
    async def ticket_assigned(self, event):
        """Send ticket assignment notification."""
        await self.send_json(event)
    
    async def ticket_commented(self, event):
        """Send new comment notification."""
        await self.send_json(event)
    
    async def sla_warning(self, event):
        """Send SLA breach warning."""
        await self.send_json(event)
