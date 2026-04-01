from django.urls import path

from ai_chat.views import ChatAPIView, ChatHistoryAPIView

urlpatterns = [
    path("ai/chat/", ChatAPIView.as_view(), name="ai-chat"),
    path("ai/chat/history/<str:lead_id>/", ChatHistoryAPIView.as_view(), name="ai-chat-history"),
]
