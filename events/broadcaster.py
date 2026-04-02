import json
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

def broadcast_event(vehicle_id, event):
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        f"vehicle_{vehicle_id}",
        {
            "type": "vehicle_event",
            "data": {
                "id": event.id,
                "event_type": event.event_type,
                "speed": event.speed,
                "latitude": event.latitude,
                "longitude": event.longitude,
                "severity": event.severity,
                "description": event.description,
                "timestamp": event.timestamp.isoformat(),
            }
        }
    )