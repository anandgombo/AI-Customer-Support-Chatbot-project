from rest_framework import serializers
from .models import FAQ, ChatHistory

class FAQSerializer(serializers.ModelSerializer):
    class Meta:
        model = FAQ
        fields = "__all__"


class ChatHistorySerializer(serializers.ModelSerializer):
    matched_faq_question = serializers.CharField(source="matched_faq.question", read_only=True)

    class Meta:
        model = ChatHistory
        fields = [
            "id",
            "session_id",
            "user_message",
            "bot_response",
            "confidence_score",
            "response_source",
            "matched_faq",
            "matched_faq_question",
            "created_at",
        ]


class ChatRequestSerializer(serializers.Serializer):
    session_id = serializers.CharField(max_length=100)
    message = serializers.CharField()