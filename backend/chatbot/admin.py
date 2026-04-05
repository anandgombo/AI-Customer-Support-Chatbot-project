from django.contrib import admin
from .models import FAQ, ChatHistory

@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ("id", "question", "category", "is_active", "created_at")
    list_filter = ("is_active", "category")
    search_fields = ("question", "answer", "category")


@admin.register(ChatHistory)
class ChatHistoryAdmin(admin.ModelAdmin):
    list_display = ("id", "session_id", "response_source", "confidence_score", "created_at")
    list_filter = ("response_source", "created_at")
    search_fields = ("session_id", "user_message", "bot_response")
    readonly_fields = ("created_at",)