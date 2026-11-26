from django import forms

class CropRecommendationForm(forms.Form):
    SOIL_CHOICES = [
        ('alluvial', 'Alluvial Soil (Loamy & Riverine)'),
        ('black', 'Black / Regur Soil (Moisture Retentive)'),
        ('red', 'Red and Yellow Soil (Porous)'),
        ('laterite', 'Laterite Soil (Acidic / Highlands)'),
        ('sandy', 'Sandy / Arid Soil (Rapid Drainage)'),
        ('clay_loam', 'Clayey Loam (High Organic Matter)'),
        ('peaty', 'Peaty / Marshy Soil'),
    ]

    location = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g. Pune, Maharashtra or Ludhiana, Punjab'
        }),
        help_text='Farm location or nearest district'
    )
    soil_type = forms.ChoiceField(
        choices=SOIL_CHOICES,
        required=True,
        widget=forms.Select(attrs={'class': 'form-select'}),
        help_text='Dominant soil texture across your plot'
    )
    nitrogen = forms.FloatField(
        min_value=0.0,
        max_value=300.0,
        initial=80.0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g. 75 - 120'
        }),
        help_text='Available Nitrogen (N) in kg/ha'
    )
    phosphorus = forms.FloatField(
        min_value=0.0,
        max_value=160.0,
        initial=45.0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g. 30 - 65'
        }),
        help_text='Available Phosphorus (P) in kg/ha'
    )
    potassium = forms.FloatField(
        min_value=0.0,
        max_value=250.0,
        initial=40.0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g. 35 - 80'
        }),
        help_text='Available Potassium (K) in kg/ha'
    )
    ph = forms.FloatField(
        min_value=3.5,
        max_value=9.5,
        initial=6.5,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.1',
            'placeholder': 'e.g. 6.5'
        }),
        help_text='Soil pH balance (Neutral is 6.5 - 7.5)'
    )
    temperature = forms.FloatField(
        min_value=5.0,
        max_value=50.0,
        initial=24.5,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.1',
            'placeholder': 'e.g. 24.5'
        }),
        help_text='Mean growing season temperature (°C)'
    )
    humidity = forms.FloatField(
        min_value=10.0,
        max_value=100.0,
        initial=68.0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.5',
            'placeholder': 'e.g. 65 - 80'
        }),
        help_text='Average relative humidity (%)'
    )
    rainfall = forms.FloatField(
        min_value=10.0,
        max_value=3500.0,
        initial=150.0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '1.0',
            'placeholder': 'e.g. 100 - 300'
        }),
        help_text='Expected seasonal rainfall (mm)'
    )
