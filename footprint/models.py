from django.db import models
from django.conf import settings

User = settings.AUTH_USER_MODEL  # Allows linking entries to any user model

class FootprintEntry(models.Model):
    ENTRY_TYPES = [
        ('travel', 'Travel'),
        ('diet', 'Diet'),
        ('electricity', 'Electricity'),
        ('waste', 'Waste')
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    entry_type = models.CharField(max_length=20, choices=ENTRY_TYPES)
    timestamp = models.DateTimeField()
    metadata = models.JSONField(default=dict)  # store raw data like km, mode, diet items
    co2_kg = models.FloatField(null=True, blank=True)
    waste_kg = models.FloatField(null=True, blank=True)
    raw_text = models.TextField(blank=True, null=True)  # optional raw description / NLP input
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.entry_type} | {self.co2_kg} kg CO₂ | {self.timestamp}"
