from django.urls import re_path

from realtime.consumers import ChatConsumer

websocket_urlpatterns = [
    re_path(r"ws/chat/(?P<lead_id>[^/]+)/$", ChatConsumer.as_asgi()),
]
