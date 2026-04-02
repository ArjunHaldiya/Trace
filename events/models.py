from django.db import models

class Vehicle(models.Model):
    vin = models.CharField(max_length=17, unique=True)
    model = models.CharField(max_length=50)
    year = models.IntegerField()
    owner_name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.year} {self.model} ({self.vin})"

class VehicleEvent(models.Model):
    SEVERITY_CHOICES = [
        ('low', 'Low'),
        ('normal', 'Normal'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]

    EVENT_TYPES = [
        ('speed_change', 'Speed Change'),
        ('hard_braking', 'Hard Braking'),
        ('collision_warning', 'Collision Warning'),
        ('autopilot_engaged', 'Autopilot Engaged'),
        ('autopilot_disengaged', 'Autopilot Disengaged'),
        ('lane_departure', 'Lane Departure'),
        ('emergency_stop', 'Emergency Stop'),
        ('normal', 'Normal'),
    ]

    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='events')
    event_type = models.CharField(max_length=50, choices=EVENT_TYPES)
    speed = models.FloatField()
    latitude = models.FloatField()
    longitude = models.FloatField()
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default='normal')
    description = models.TextField(blank=True)
    timestamp = models.DateTimeField()

    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['vehicle', 'timestamp']),
            models.Index(fields=['severity']),
        ]

    def __str__(self):
        return f"{self.vehicle.vin} - {self.event_type} at {self.timestamp}"