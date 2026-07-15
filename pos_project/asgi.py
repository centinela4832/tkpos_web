import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from apps.sales import routing as sales_routing

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pos_project.settings')

application = ProtocolTypeRouter({
    'http': get_asgi_application(),
    'websocket': AuthMiddlewareStack(
        URLRouter(sales_routing.websocket_urlpatterns)
    ),
})
