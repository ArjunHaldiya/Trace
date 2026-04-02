import os
import django
import random
from datetime import datetime, timedelta, timezone

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'trace.settings')
django.setup()

from events.models import Vehicle, VehicleEvent

# clear existing data
VehicleEvent.objects.all().delete()
Vehicle.objects.all().delete()

vehicles_data = [
    {"vin": "5YJ3E1EA1NF000001", "model": "Model 3", "year": 2023, "owner": "James Wilson"},
    {"vin": "5YJ3E1EA1NF000002", "model": "Model Y", "year": 2023, "owner": "Sarah Chen"},
    {"vin": "5YJ3E1EA1NF000003", "model": "Model S", "year": 2022, "owner": "Mike Johnson"},
    {"vin": "5YJ3E1EA1NF000004", "model": "Model X", "year": 2022, "owner": "Emma Davis"},
    {"vin": "5YJ3E1EA1NF000005", "model": "Model 3", "year": 2024, "owner": "Alex Kim"},
]

vehicles = []
for vd in vehicles_data:
    v = Vehicle.objects.create(
        vin=vd["vin"],
        model=vd["model"],
        year=vd["year"],
        owner_name=vd["owner"]
    )
    vehicles.append(v)
    print(f"Created vehicle: {v}")

def generate_events(vehicle, count=200):
    events = []
    base_time = datetime.now(timezone.utc) - timedelta(hours=24)
    speed = 60.0

    for i in range(count):
        timestamp = base_time + timedelta(seconds=i * 30)
        speed = max(0, min(120, speed + random.uniform(-10, 10)))
        event_type = 'normal'
        severity = 'normal'
        description = ''

        # inject realistic incident sequence every 50 events
        if i % 50 == 40:
            event_type = 'collision_warning'
            severity = 'critical'
            description = 'Forward collision warning triggered'
            speed = speed * 0.8
        elif i % 50 == 41:
            event_type = 'hard_braking'
            severity = 'critical'
            description = 'Hard braking event detected'
            speed = speed * 0.4
        elif i % 50 == 42:
            event_type = 'emergency_stop'
            severity = 'critical'
            description = 'Vehicle came to emergency stop'
            speed = 0
        elif i % 50 == 45:
            event_type = 'autopilot_disengaged'
            severity = 'high'
            description = 'Autopilot disengaged by driver'
        elif i % 20 == 0:
            event_type = 'autopilot_engaged'
            severity = 'low'
            description = 'Autopilot engaged on highway'
        elif i % 15 == 0:
            event_type = 'lane_departure'
            severity = 'high'
            description = 'Lane departure warning'

        events.append(VehicleEvent(
            vehicle=vehicle,
            event_type=event_type,
            speed=round(speed, 1),
            latitude=37.4419 + random.uniform(-0.05, 0.05),
            longitude=-122.1430 + random.uniform(-0.05, 0.05),
            severity=severity,
            description=description,
            timestamp=timestamp
        ))

    VehicleEvent.objects.bulk_create(events)
    print(f"Created {count} events for {vehicle.vin}")

for vehicle in vehicles:
    generate_events(vehicle)

print(f"\nDone. {Vehicle.objects.count()} vehicles, {VehicleEvent.objects.count()} events.")