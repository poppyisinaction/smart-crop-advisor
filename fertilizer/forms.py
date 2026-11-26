from django import forms
from .services import CROP_NUTRIENT_TARGETS
from soil.models import SoilAnalysis

CROP_CHOICES = [(c, c) for c in CROP_NUTRIENT_TARGETS.keys()]

STAGE_CHOICES = [
    ('basal', 'Basal Application (Sowing / Seedbed Preparation)'),
    ('vegetative', 'Active Vegetative / Tillering Stage'),
    ('flowering', 'Flowering / Bloom Initiation Stage'),
    ('fruiting', 'Fruiting / Grain Bulking Stage'),
]

class FertilizerForm(forms.Form):
    crop_name = forms.ChoiceField(
        choices=CROP_CHOICES,
        initial='Wheat',
        widget=forms.Select(attrs={'class': 'form-select'}),
        help_text='Target crop to calculate nutrient requirements'
    )
    soil_type = forms.ChoiceField(
        choices=SoilAnalysis.SOIL_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    crop_stage = forms.ChoiceField(
        choices=STAGE_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    nitrogen = forms.FloatField(
        min_value=0.0,
        max_value=400.0,
        initial=75.0,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 60 - 100'}),
        help_text='Measured soil Nitrogen (N) in kg/ha'
    )
    phosphorus = forms.FloatField(
        min_value=0.0,
        max_value=150.0,
        initial=28.0,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 25 - 45'}),
        help_text='Measured soil Phosphorus (P) in kg/ha'
    )
    potassium = forms.FloatField(
        min_value=0.0,
        max_value=300.0,
        initial=35.0,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 30 - 60'}),
        help_text='Measured soil Potassium (K) in kg/ha'
    )
