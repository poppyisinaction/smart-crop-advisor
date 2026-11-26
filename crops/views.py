from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import CropRecommendationForm
from .models import CropRecommendation, CropInfo
from .services import evaluate_crop_recommendation, CROP_AGRONOMIC_PROFILES

@login_required
def recommend_crop_view(request):
    user_profile = getattr(request.user, 'profile', None)
    initial_data = {}
    if user_profile:
        if user_profile.farm_location:
            initial_data['location'] = user_profile.farm_location
        if user_profile.primary_soil_type:
            initial_data['soil_type'] = user_profile.primary_soil_type

    if request.method == 'POST':
        form = CropRecommendationForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            result = evaluate_crop_recommendation(data)
            
            # Save into database
            recommendation = CropRecommendation.objects.create(
                user=request.user,
                nitrogen=data['nitrogen'],
                phosphorus=data['phosphorus'],
                potassium=data['potassium'],
                ph=data['ph'],
                temperature=data['temperature'],
                humidity=data['humidity'],
                rainfall=data['rainfall'],
                soil_type=data['soil_type'],
                location=data['location'],
                recommended_crop=result['recommended_crop'],
                confidence_score=result['confidence_score'],
                alternative_crops=result['alternative_crops'],
                suitability_reason=result['suitability_reason'],
                growing_conditions=result['growing_conditions'],
                estimated_duration=result['estimated_duration'],
                fertilizer_suggestion=result['fertilizer_suggestion'],
                irrigation_suggestion=result['irrigation_suggestion'],
                model_type=result['model_type']
            )
            messages.success(request, f"Advisory ready: {result['recommended_crop']} has a {result['confidence_score']}% suitability match!")
            return redirect('crops:result', pk=recommendation.pk)
        else:
            messages.error(request, "Please check the values entered in the form.")
    else:
        form = CropRecommendationForm(initial=initial_data)

    return render(request, 'crops/crop_form.html', {'form': form})

@login_required
def crop_result_view(request, pk):
    recommendation = get_object_or_404(CropRecommendation, pk=pk, user=request.user)
    
    # Try to find corresponding CropInfo from catalog
    crop_info = CropInfo.objects.filter(name__iexact=recommendation.recommended_crop).first()

    return render(request, 'crops/crop_result.html', {
        'recommendation': recommendation,
        'crop_info': crop_info,
    })

@login_required
def crop_history_view(request):
    history = CropRecommendation.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'crops/crop_history.html', {'history': history})

def crop_catalog_view(request):
    category = request.GET.get('category', '')
    crops = CropInfo.objects.all()
    if category:
        crops = crops.filter(category=category)
    return render(request, 'crops/crop_catalog.html', {
        'crops': crops,
        'current_category': category,
        'categories': CropInfo.CATEGORY_CHOICES,
    })

def crop_detail_view(request, name):
    crop = get_object_or_404(CropInfo, name__iexact=name)
    return render(request, 'crops/crop_detail.html', {'crop': crop})
