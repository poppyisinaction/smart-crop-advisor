from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import FertilizerForm
from .models import FertilizerRecommendation
from .services import calculate_fertilizer_recommendation

@login_required
def fertilizer_recommend_view(request):
    profile = getattr(request.user, 'profile', None)
    initial_data = {}
    if profile and profile.primary_soil_type:
        initial_data['soil_type'] = profile.primary_soil_type

    if request.method == 'POST':
        form = FertilizerForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            result = calculate_fertilizer_recommendation(data)

            record = FertilizerRecommendation.objects.create(
                user=request.user,
                crop_name=result['crop_name'],
                soil_type=result['soil_type'],
                crop_stage=data['crop_stage'],
                nitrogen=data['nitrogen'],
                phosphorus=data['phosphorus'],
                potassium=data['potassium'],
                target_n=result['target_n'],
                target_p=result['target_p'],
                target_k=result['target_k'],
                n_gap=result['n_gap'],
                p_gap=result['p_gap'],
                k_gap=result['k_gap'],
                primary_fertilizer=result['primary_fertilizer'],
                dosage_guidance=result['dosage_guidance'],
                reason_explanation=result['reason_explanation'],
                deficiency_summary=result['deficiency_summary'],
                secondary_options=result['secondary_options'],
                application_schedule=result['application_schedule'],
                safety_precautions=result['safety_precautions']
            )

            messages.success(request, f"Nutrient schedule formulated for {result['crop_name']}!")
            return redirect('fertilizer:result', pk=record.pk)
        else:
            messages.error(request, "Please check the entered fertilizer values.")
    else:
        form = FertilizerForm(initial=initial_data)

    return render(request, 'fertilizer/fertilizer_form.html', {'form': form})

@login_required
def fertilizer_result_view(request, pk):
    rec = get_object_or_404(FertilizerRecommendation, pk=pk, user=request.user)
    return render(request, 'fertilizer/fertilizer_result.html', {'rec': rec})

@login_required
def fertilizer_history_view(request):
    history = FertilizerRecommendation.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'fertilizer/fertilizer_history.html', {'history': history})
