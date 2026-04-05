from django.urls import path
from .views import chat_page
from .api_views import ChatAPIView, ChatHistoryAPIView, FAQListAPIView

urlpatterns = [
    path("", chat_page, name="chat_page"),
    path("api/chat/", ChatAPIView.as_view(), name="api_chat"),
    path("api/history/", ChatHistoryAPIView.as_view(), name="api_history"),
    path("api/faqs/", FAQListAPIView.as_view(), name="api_faqs"),
]