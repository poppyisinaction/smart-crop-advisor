from django import forms
from .models import SoilAnalysis

class SoilAnalysisForm(forms.Form):
    sample_name = forms.CharField(
        max_length=120,
        initial='Main Farmland Plot A',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. South Field, Block 2'})
    )
    location = forms.CharField(
        max_length=150,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Village, District or Region'})
    )
    soil_type = forms.ChoiceField(
        choices=SoilAnalysis.SOIL_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    nitrogen = forms.FloatField(
        min_value=0.0,
        max_value=600.0,
        initial=240.0,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 150 - 350'}),
        help_text='Available Nitrogen (N) in kg/ha'
    )
    phosphorus = forms.FloatField(
        min_value=0.0,
        max_value=150.0,
        initial=32.0,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 20 - 50'}),
        help_text='Available Phosphorus (P) in kg/ha'
    )
    potassium = forms.FloatField(
        min_value=0.0,
        max_value=500.0,
        initial=195.0,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 150 - 280'}),
        help_text='Available Potassium (K) in kg/ha'
    )
    ph = forms.FloatField(
        min_value=3.5,
        max_value=10.0,
        initial=6.8,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'placeholder': 'e.g. 6.8'}),
        help_text='Soil pH reaction (Ideal: 6.5 - 7.5)'
    )
    organic_carbon = forms.FloatField(
        min_value=0.05,
        max_value=5.0,
        initial=0.72,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': 'e.g. 0.5 - 1.2'}),
        help_text='Soil Organic Carbon (SOC) in %'
    )
