from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from ai_chat.models import Lead
from ai_chat.serializers import ChatRequestSerializer, ConversationTurnSerializer
from ai_chat.services import handle_message


class ChatAPIView(APIView):
    def post(self, request):
        serializer = ChatRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        payload = handle_message(
            message=serializer.validated_data["message"],
            lead_id=serializer.validated_data["lead_id"],
        )
        return Response(payload, status=status.HTTP_200_OK)


class ChatHistoryAPIView(APIView):
    def get(self, request, lead_id: str):
        lead = Lead.objects.filter(external_id=lead_id).first()
        if not lead:
            return Response([], status=status.HTTP_200_OK)
        turns = lead.turns.all()
        serializer = ConversationTurnSerializer(turns, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
