from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import DiseaseUploadForm
from .models import DiseaseDetection
from .services import validate_uploaded_image, analyze_leaf_image

@login_required
def disease_detect_view(request):
    if request.method == 'POST':
        form = DiseaseUploadForm(request.POST, request.FILES)
        if form.is_valid():
            image_file = form.cleaned_data['image']
            crop_name = form.cleaned_data['crop_name']

            # Validate uploaded file
            is_valid, err_msg = validate_uploaded_image(image_file)
            if not is_valid:
                messages.error(request, err_msg)
                return render(request, 'disease/disease_form.html', {'form': form})

            # Create preliminary record to get path on disk
            record = DiseaseDetection.objects.create(
                user=request.user,
                image=image_file,
                crop_name=crop_name,
                detected_disease="Processing...",
                confidence_score=0.0,
                symptoms="",
                preventive_measures="",
                treatment_options=""
            )

            # Analyze image using pathology diagnostic service
            analysis = analyze_leaf_image(record.image.path, crop_name)

            record.detected_disease = analysis['detected_disease']
            record.confidence_score = analysis['confidence_score']
            record.is_healthy = analysis['is_healthy']
            record.symptoms = analysis['symptoms']
            record.preventive_measures = analysis['preventive_measures']
            record.treatment_options = analysis['treatment_options']
            record.organic_control = analysis['organic_control']
            record.chemical_control = analysis['chemical_control']
            record.model_used = analysis['model_used']
            record.save()

            messages.success(request, f"Diagnosis: {record.detected_disease} ({record.confidence_score}% confidence)")
            return redirect('disease:result', pk=record.pk)
        else:
            messages.error(request, "Please attach a valid leaf image.")
    else:
        form = DiseaseUploadForm()

    return render(request, 'disease/disease_form.html', {'form': form})

@login_required
def disease_result_view(request, pk):
    detection = get_object_or_404(DiseaseDetection, pk=pk, user=request.user)
    return render(request, 'disease/disease_result.html', {'detection': detection})

@login_required
def disease_history_view(request):
    history = DiseaseDetection.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'disease/disease_history.html', {'history': history})
