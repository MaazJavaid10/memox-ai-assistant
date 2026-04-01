from rest_framework import serializers

from ai_chat.models import ConversationTurn


class ChatRequestSerializer(serializers.Serializer):
    lead_id = serializers.CharField(max_length=64)
    message = serializers.CharField()


class ConversationTurnSerializer(serializers.ModelSerializer):
    class Meta:
        model = ConversationTurn
        fields = ["id", "role", "message", "response_payload", "created_at"]
