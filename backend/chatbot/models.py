from django.db import models

class FAQ(models.Model):
    question = models.CharField(max_length=500)
    answer = models.TextField()
    category = models.CharField(max_length=100, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    embedding_cache = models.JSONField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.question[:80]


class ChatHistory(models.Model):
    session_id = models.CharField(max_length=100, db_index=True)
    user_message = models.TextField()
    bot_response = models.TextField()
    matched_faq = models.ForeignKey(
        FAQ,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="chat_logs"
    )
    confidence_score = models.FloatField(default=0.0)
    response_source = models.CharField(
        max_length=50,
        choices=[
            ("faq", "FAQ"),
            ("ai", "AI"),
            ("fallback", "Fallback"),
            ("error", "Error"),
        ],
        default="fallback"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.session_id} - {self.created_at}"