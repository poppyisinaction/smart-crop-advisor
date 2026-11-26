from django.contrib import admin
from .models import KnowledgeArticle

@admin.register(KnowledgeArticle)
class KnowledgeArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'author_name', 'read_time_minutes', 'is_featured', 'is_published', 'created_at')
    list_filter = ('category', 'is_featured', 'is_published', 'created_at')
    search_fields = ('title', 'summary', 'content', 'author_name')
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ('is_featured', 'is_published')
