from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import SoilAnalysisForm
from .models import SoilAnalysis
from .services import analyze_soil_metrics

@login_required
def soil_analysis_view(request):
    profile = getattr(request.user, 'profile', None)
    initial_data = {}
    if profile:
        if profile.farm_location:
            initial_data['location'] = profile.farm_location
        if profile.primary_soil_type:
            initial_data['soil_type'] = profile.primary_soil_type

    if request.method == 'POST':
        form = SoilAnalysisForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            result = analyze_soil_metrics(data)

            soil_record = SoilAnalysis.objects.create(
                user=request.user,
                sample_name=data['sample_name'],
                location=data.get('location', ''),
                soil_type=data['soil_type'],
                nitrogen=data['nitrogen'],
                phosphorus=data['phosphorus'],
                potassium=data['potassium'],
                ph=data['ph'],
                organic_carbon=data['organic_carbon'],
                soil_health_score=result['health_score'],
                health_grade=result['health_grade'],
                nitrogen_status=result['nitrogen_status'],
                phosphorus_status=result['phosphorus_status'],
                potassium_status=result['potassium_status'],
                ph_status=result['ph_status'],
                organic_matter_status=result['organic_matter_status'],
                recommendations=result['recommendations']
            )
            messages.success(request, f"Soil diagnostics complete: Score is {result['health_score']}/100 ({result['health_grade']})")
            return redirect('soil:result', pk=soil_record.pk)
        else:
            messages.error(request, "Please review the entered soil nutrient values.")
    else:
        form = SoilAnalysisForm(initial=initial_data)

    return render(request, 'soil/soil_form.html', {'form': form})

@login_required
def soil_result_view(request, pk):
    analysis = get_object_or_404(SoilAnalysis, pk=pk, user=request.user)
    
    # Generate radar chart data
    chart_data = {
        "labels": ["Nitrogen", "Phosphorus", "Potassium", "pH Neutrality", "Organic Carbon"],
        "actual": [
            min(100, round((analysis.nitrogen / 350.0) * 100)),
            min(100, round((analysis.phosphorus / 45.0) * 100)),
            min(100, round((analysis.potassium / 250.0) * 100)),
            min(100, round((1.0 - abs(analysis.ph - 6.8) / 3.0) * 100)),
            min(100, round((analysis.organic_carbon / 1.0) * 100))
        ],
        "benchmark": [100, 100, 100, 100, 100]
    }

    return render(request, 'soil/soil_result.html', {
        'analysis': analysis,
        'chart_data': chart_data,
    })

@login_required
def soil_history_view(request):
    history = SoilAnalysis.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'soil/soil_history.html', {'history': history})
