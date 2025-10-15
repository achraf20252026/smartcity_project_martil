# hydroblock/serializers.py
from rest_framework import serializers
from .models import WaterData

class WaterDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = WaterData
        fields = ['consumption_liters', 'recycled_liters', 'humidity_percentage']