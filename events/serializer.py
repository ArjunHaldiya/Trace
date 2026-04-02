from rest_framework import serializers
from .models import Vehicle, VehicleEvent

class VehicleEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = VehicleEvent
        fields = ['id', 'event_type', 'speed', 'latitude', 'longitude', 'severity', 'description', 'timestamp']

class VehicleSerializer(serializers.ModelSerializer):
    event_count = serializers.IntegerField(read_only=True)
    anomaly_count = serializers.IntegerField(read_only=True)
    last_seen = serializers.DateTimeField(read_only=True)
    
    class Meta:
        model = Vehicle
        fields = ['id', 'vin', 'model', 'year', 'owner_name', 'event_count', 'anomaly_count', 'last_seen']