from django.shortcuts import render
import uuid

def chat_page(request):
    session_id = request.GET.get("session_id") or str(uuid.uuid4())[:12]
    return render(request, "chat.html", {"session_id": session_id})