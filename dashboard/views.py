from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import KnowledgeArticle
from crops.models import CropRecommendation, CropInfo
from soil.models import SoilAnalysis
from disease.models import DiseaseDetection
from chatbot.models import ChatConversation
from fertilizer.models import FertilizerRecommendation
from weather.services import get_weather_advisory

def home_view(request):
    featured_articles = KnowledgeArticle.objects.filter(is_published=True)[:3]
    total_crops_supported = 24
    
    return render(request, 'dashboard/home.html', {
        'articles': featured_articles,
        'total_crops': total_crops_supported,
    })

@login_required
def user_dashboard_view(request):
    user = request.user
    profile = getattr(user, 'profile', None)
    
    # User-specific statistics
    crop_recs = CropRecommendation.objects.filter(user=user).order_by('-created_at')
    soil_tests = SoilAnalysis.objects.filter(user=user).order_by('-created_at')
    disease_checks = DiseaseDetection.objects.filter(user=user).order_by('-created_at')
    fertilizer_plans = FertilizerRecommendation.objects.filter(user=user).order_by('-created_at')
    chat_conversations = ChatConversation.objects.filter(user=user).order_by('-updated_at')[:4]
    
    total_crop_recs = crop_recs.count()
    total_soil_tests = soil_tests.count()
    total_disease_checks = disease_checks.count()
    total_fertilizer_plans = fertilizer_plans.count()
    
    # Weather summary based on user profile location or default
    default_city = profile.farm_location if (profile and profile.farm_location) else 'Nagpur'
    weather_summary = get_weather_advisory(default_city)
    
    context = {
        'user': user,
        'profile': profile,
        'total_crop_recs': total_crop_recs,
        'total_soil_tests': total_soil_tests,
        'total_disease_checks': total_disease_checks,
        'total_fertilizer_plans': total_fertilizer_plans,
        'recent_crop_recs': crop_recs[:5],
        'recent_soil_tests': soil_tests[:4],
        'recent_disease_checks': disease_checks[:4],
        'recent_chats': chat_conversations,
        'weather': weather_summary,
    }
    return render(request, 'dashboard/dashboard.html', context)

def knowledge_list_view(request):
    category = request.GET.get('category', '')
    query = request.GET.get('q', '').strip()
    
    articles = KnowledgeArticle.objects.filter(is_published=True)
    if category:
        articles = articles.filter(category=category)
    if query:
        articles = articles.filter(title__icontains=query)
        
    return render(request, 'dashboard/articles.html', {
        'articles': articles,
        'current_category': category,
        'categories': KnowledgeArticle.CATEGORY_CHOICES,
        'query': query,
    })

def knowledge_detail_view(request, slug):
    article = get_object_or_404(KnowledgeArticle, slug=slug, is_published=True)
    related_articles = KnowledgeArticle.objects.filter(
        category=article.category, is_published=True
    ).exclude(id=article.id)[:3]
    
    return render(request, 'dashboard/article_detail.html', {
        'article': article,
        'related_articles': related_articles,
    })
