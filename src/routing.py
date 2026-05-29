from channels.auth import AuthMiddlewareStack
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.security.websocket import AllowedHostsOriginValidator
from django.urls import path, re_path
from src.middleware.socket_middlewares import DjangoTokenAuthMiddleware

# from apps.practice.consumers import PublicChatConsumer



application = ProtocolTypeRouter({
    'websocket': AllowedHostsOriginValidator(
        DjangoTokenAuthMiddleware(
            URLRouter([
                # path("group_chat/", PublicChatConsumer.as_asgi(), name="group_chat"),
            ])
        )
    ),
})