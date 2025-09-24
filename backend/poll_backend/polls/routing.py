from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    re_path(r'ws/poll/(?P<poll_id>\d+)/$', consumers.PollConsumer.as_asgi()),
    re_path(r'ws/polls/$', consumers.PollListConsumer.as_asgi()),
]