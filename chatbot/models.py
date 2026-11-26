from django.db import models
from django.contrib.auth.models import User

class ChatConversation(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chat_conversations', null=True, blank=True)
    session_key = models.CharField(max_length=64, blank=True, default='')
    title = models.CharField(max_length=200, default='Agronomy Advisory Session')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']
        verbose_name = 'Chat Conversation'
        verbose_name_plural = 'Chat Conversations'

    def __str__(self):
        user_str = self.user.username if self.user else f"Guest ({self.session_key[:8]})"
        return f"{self.title} - {user_str}"

class ChatMessage(models.Model):
    SENDER_CHOICES = [
        ('user', 'Farmer / User'),
        ('ai', 'Crop Advisor AI'),
    ]

    conversation = models.ForeignKey(ChatConversation, on_delete=models.CASCADE, related_name='messages')
    sender = models.CharField(max_length=10, choices=SENDER_CHOICES)
    content = models.TextField()
    is_fallback = models.BooleanField(default=False, help_text='True if generated via local Agronomic Knowledge Engine')
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['timestamp']
        verbose_name = 'Chat Message'
        verbose_name_plural = 'Chat Messages'

    def __str__(self):
        return f"[{self.sender.upper()}] {self.content[:40]}..."
