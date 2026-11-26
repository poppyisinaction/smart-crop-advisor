from django import forms
from .models import DiseaseDetection

class DiseaseUploadForm(forms.Form):
    crop_name = forms.ChoiceField(
        choices=DiseaseDetection.CROP_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'cropSelect'}),
        help_text='Select the host crop for targeted pathology screening'
    )
    image = forms.ImageField(
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'id': 'leafImageInput',
            'accept': 'image/jpeg,image/png,image/webp'
        }),
        help_text='Upload a clear photo of the infected or healthy leaf (Max 5MB)'
    )
