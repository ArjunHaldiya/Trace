import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from django.urls import path
from events.consumers import EventConsumer

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'trace.settings')

application = ProtocolTypeRouter({
    "http": get_asgi_application(),
    "websocket": AuthMiddlewareStack(
        URLRouter([
            path("ws/vehicles/<int:vehicle_id>/events/", EventConsumer.as_asgi()),
        ])
    ),
})