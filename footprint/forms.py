from django import forms

class FootprintForm(forms.Form):
    CATEGORY_CHOICES = [
        ('travel', 'Travel'),
        ('diet', 'Diet'),
        ('electricity', 'Electricity'),
        ('waste', 'Waste')
    ]
    
    entry_type = forms.ChoiceField(choices=CATEGORY_CHOICES, label="Category")
    
    # Travel fields
    travel_mode = forms.ChoiceField(
        choices=[('car','Car'),('bus','Bus'),('train','Train'),('flight','Flight')],
        required=False
    )
    distance_km = forms.FloatField(required=False, label="Distance (km)")
    
    # Diet fields
    diet_type = forms.ChoiceField(
        choices=[('veg','Vegetarian'),('nonveg','Non-Vegetarian'),('vegan','Vegan')],
        required=False
    )
    meals_per_day = forms.IntegerField(required=False)
    
    # Electricity fields
    electricity_kwh = forms.FloatField(required=False, label="Monthly kWh")
    
    # Waste fields
    waste_kg = forms.FloatField(required=False, label="Waste generated (kg)")
