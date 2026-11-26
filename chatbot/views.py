import json
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST, require_GET
from .models import ChatConversation, ChatMessage
from .services import process_chat_message

def get_or_create_user_conversation(request):
    """Retrieves or creates active conversation for logged in user or guest session."""
    if request.user.is_authenticated:
        conversation = ChatConversation.objects.filter(user=request.user).first()
        if not conversation:
            conversation = ChatConversation.objects.create(
                user=request.user,
                title="Agricultural Advisory Session"
            )
        return conversation
    else:
        if not request.session.session_key:
            request.session.create()
        session_key = request.session.session_key
        conversation = ChatConversation.objects.filter(session_key=session_key).first()
        if not conversation:
            conversation = ChatConversation.objects.create(
                session_key=session_key,
                title="Guest Farming Consultation"
            )
        return conversation

@ensure_csrf_cookie
def chat_page_view(request):
    conversation = get_or_create_user_conversation(request)
    messages = conversation.messages.all().order_by('timestamp')
    
    past_conversations = []
    if request.user.is_authenticated:
        past_conversations = ChatConversation.objects.filter(user=request.user).order_by('-updated_at')

    return render(request, 'chatbot/chat_page.html', {
        'conversation': conversation,
        'chat_messages': messages,
        'past_conversations': past_conversations,
    })

@require_POST
def chat_message_api(request):
    try:
        body = json.loads(request.body.decode('utf-8'))
        message_text = body.get('message', '').strip()
    except Exception:
        message_text = request.POST.get('message', '').strip()

    if not message_text:
        return JsonResponse({'error': 'Message content cannot be empty'}, status=400)

    conversation = get_or_create_user_conversation(request)
    ai_reply = process_chat_message(conversation, message_text)

    return JsonResponse({
        'status': 'success',
        'reply': ai_reply,
        'conversation_id': conversation.id,
        'conversation_title': conversation.title
    })

@require_GET
def chat_history_api(request):
    conversation = get_or_create_user_conversation(request)
    msgs = conversation.messages.all().order_by('timestamp')
    
    data = [
        {
            'id': m.id,
            'sender': m.sender,
            'content': m.content,
            'is_fallback': m.is_fallback,
            'timestamp': m.timestamp.strftime('%H:%M')
        }
        for m in msgs
    ]
    return JsonResponse({'messages': data, 'conversation_title': conversation.title})

@require_POST
def chat_clear_api(request):
    conversation = get_or_create_user_conversation(request)
    conversation.messages.all().delete()
    conversation.title = "Agronomy Advisory Session"
    conversation.save()
    return JsonResponse({'status': 'cleared'})
