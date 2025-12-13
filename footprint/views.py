# footprint/views.py
from django.shortcuts import render
from django.utils import timezone
from .models import FootprintEntry

# Conversion rate
INR_TO_USD = 88  # 1 USD = 88 INR

# Weekly average emissions factors (kg CO₂ per unit)
DIET_IMPACT = {
    'vegan': 2.0,
    'vegetarian': 3.0,
    'pescatarian': 4.0,
    'omnivore': 5.0
}

VEHICLE_IMPACT = {
    'car': {'petrol': 0.21, 'diesel': 0.25, 'electric': 0.05},
    'bike': {'petrol': 0.05, 'electric': 0.01},
    'walk': 0,
    'public': 0.03
}

HEATING_IMPACT = {'electricity': 0.5, 'natural_gas': 0.8, 'oil': 1.0, 'wood': 0.7}  # kg CO₂ per kWh/week
SHOWER_IMPACT = 0.05  # kg CO₂ per minute
COOKING_IMPACT = {'electricity': 0.1, 'gas': 0.2, 'wood': 0.3}  # kg CO₂ per session
WASTE_IMPACT = 0.5  # kg CO₂ per waste bag
SCREEN_IMPACT = 0.2  # kg CO₂ per hour screen time
GROCERY_IMPACT = 0.1  # kg CO₂ per USD spent

def user_input(request):
    return render(request, 'footprint/home.html')

def dashboard(request):
    return render(request, 'footprint/dashboard.html')

def result(request):
    if request.method == 'POST':
        # --- read inputs ---
        sex = request.POST.get('sex')
        diet = request.POST.get('diet')
        shower = float(request.POST.get('shower', 0))
        heating = request.POST.get('heating')
        flights = float(request.POST.get('flights', 0))
        grocery_inr = float(request.POST.get('grocery', 0))
        waste_bag = float(request.POST.get('waste_bag', 0))
        screen_time = float(request.POST.get('screen_time', 0))
        energy_efficiency = request.POST.get('energy_efficiency')
        recycling = request.POST.get('recycling')
        cooking = request.POST.get('cooking')

        transport_distances = {
            'car': float(request.POST.get('car', 0)),
            'bike': float(request.POST.get('bike', 0)),
            'walk': float(request.POST.get('walk', 0)),
            'public': float(request.POST.get('public', 0)),
        }

        # --- 1️⃣ Diet impact ---
        diet_value = DIET_IMPACT.get(diet, 4.0)

        # --- 2️⃣ Transport impact ---
        transport_value = 0
        for t, dist in transport_distances.items():
            if t in VEHICLE_IMPACT and isinstance(VEHICLE_IMPACT[t], dict):
                vehicle_type = request.POST.get(f'{t}_type', '').lower()
                factor = VEHICLE_IMPACT[t].get(vehicle_type, 0)
                transport_value += dist * factor
            else:
                transport_value += dist * VEHICLE_IMPACT.get(t, 0)

        # --- 3️⃣ Air travel (per week) ---
        flight_value = (flights * 250) / 52  # Convert annual flights to weekly

        # --- 4️⃣ Energy & heating (weekly) ---
        weekly_electricity = float(request.POST.get('electricity', 0)) / 4  # kWh/week approx
        energy_value = HEATING_IMPACT.get(heating, 0.5) * weekly_electricity + shower * SHOWER_IMPACT

        # --- 5️⃣ Other impacts ---
        grocery_usd = grocery_inr / INR_TO_USD if INR_TO_USD else 0
        grocery_value = grocery_usd * GROCERY_IMPACT
        waste_value = waste_bag * WASTE_IMPACT
        screen_value = screen_time * SCREEN_IMPACT
        cooking_value = COOKING_IMPACT.get(cooking, 0.1)

        other_value = grocery_value + waste_value + screen_value + cooking_value

        # --- 6️⃣ Total footprint (before factors) ---
        footprint = diet_value + transport_value + flight_value + energy_value + other_value

        # Apply efficiency factor
        efficiency_factor = {'high': 0.9, 'medium': 1, 'low': 1.1}
        footprint *= efficiency_factor.get(energy_efficiency, 1)

        # Recycling adjustment
        if recycling == 'yes':
            footprint *= 0.9

        footprint = round(footprint, 2)

        # --- Save to DB as FootprintEntry ---
        try:
            metadata = {
                "Sex": sex,
                "Diet": diet,
                "Shower_min": shower,
                "Heating": heating,
                "Flights_per_year": flights,
                "Grocery_INR": grocery_inr,
                "Waste_bags": waste_bag,
                "Screen_hours": screen_time,
                "Energy_efficiency": energy_efficiency,
                "Recycling": recycling,
                "Cooking": cooking,
                "Transport": {
                    "car": {
                        "dist_km": transport_distances.get('car', 0),
                        "type": request.POST.get('car_type', '')
                    },
                    "bike": {
                        "dist_km": transport_distances.get('bike', 0),
                        "type": request.POST.get('bike_type', '')
                    },
                    "walk_km": transport_distances.get('walk', 0),
                    "public_km": transport_distances.get('public', 0),
                },
                "computed_breakdown": {
                    "diet_value": diet_value,
                    "transport_value": transport_value,
                    "flight_value": flight_value,
                    "energy_value": energy_value,
                    "other_value": other_value,
                }
            }

            FootprintEntry.objects.create(
                user=request.user if request.user.is_authenticated else None,
                entry_type="travel",
                timestamp=timezone.now(),
                metadata=metadata,
                co2_kg=footprint,
                waste_kg=waste_value if 'waste_value' in locals() else None,
                raw_text=request.POST.get('notes', "")  # optional notes input
            )
        except Exception as e:
            # print error during development so you can debug quickly
            print("Error saving FootprintEntry:", e)

        # --- Recommendations ---
        recommendations = []
        if diet in ['omnivore', 'pescatarian']:
            recommendations.append("Consider reducing meat consumption to lower dietary emissions.")
        if transport_distances.get('car', 0) > 0:
            recommendations.append("Use public transport, carpool, or bike/walk more.")
        if flights > 0:
            recommendations.append("Reduce air travel or offset emissions via carbon credits.")
        if shower > 10:
            recommendations.append("Take shorter showers to save water and energy.")
        if grocery_inr > 5000:
            recommendations.append("Prefer local and seasonal foods to reduce grocery footprint.")
        if waste_bag > 3:
            recommendations.append("Reduce, reuse, and recycle waste more efficiently.")
        if screen_time > 5:
            recommendations.append("Limit screen/device usage to save electricity.")
        if energy_efficiency == 'low':
            recommendations.append("Improve energy efficiency at home.")
        if recycling != 'yes':
            recommendations.append("Start recycling household waste.")
        if cooking in ['gas', 'wood']:
            recommendations.append("Switch to electricity or energy-efficient cooking methods.")

        context = {
            'footprint': footprint,
            'recommendations': recommendations,
            'diet_impact': diet_value,
            'transport_impact': transport_value,
            'energy_impact': energy_value,
            'flight_impact': flight_value,
            'other_impact': other_value,
        }

        return render(request, 'footprint/result.html', context)

    # GET request: show form
    return render(request, 'footprint/home.html')
