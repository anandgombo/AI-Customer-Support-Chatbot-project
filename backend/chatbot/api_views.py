from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import ChatHistory, FAQ
from .serializers import ChatRequestSerializer, ChatHistorySerializer, FAQSerializer
from .services import AIServiceClient

class ChatAPIView(APIView):
    def post(self, request):
        serializer = ChatRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        session_id = serializer.validated_data["session_id"]
        message = serializer.validated_data["message"]

        ai_result = AIServiceClient.ask_chatbot(message)

        chat = ChatHistory.objects.create(
            session_id=session_id,
            user_message=message,
            bot_response=ai_result.get("response", ""),
            confidence_score=ai_result.get("confidence_score", 0.0),
            response_source=ai_result.get("source", "fallback"),
            matched_faq_id=ai_result.get("matched_faq_id"),
        )

        return Response(
            {
                "message": "Chat processed successfully",
                "data": ChatHistorySerializer(chat).data,
            },
            status=status.HTTP_200_OK,
        )


class ChatHistoryAPIView(APIView):
    def get(self, request):
        session_id = request.GET.get("session_id")
        queryset = ChatHistory.objects.all().order_by("created_at")
        if session_id:
            queryset = queryset.filter(session_id=session_id)
        serializer = ChatHistorySerializer(queryset, many=True)
        return Response(serializer.data)


class FAQListAPIView(APIView):
    def get(self, request):
        faqs = FAQ.objects.filter(is_active=True).order_by("-created_at")
        serializer = FAQSerializer(faqs, many=True)
        return Response(serializer.data)