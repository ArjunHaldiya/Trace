import time
import random
from datetime import datetime, timezone
from django.core.management.base import BaseCommand
from events.models import Vehicle, VehicleEvent
from events.broadcaster import broadcast_event

class Command(BaseCommand):
    help = 'Simulate live vehicle events'

    def handle(self, *args, **kwargs):
        vehicles = list(Vehicle.objects.all())
        if not vehicles:
            self.stdout.write("No vehicles found. Run seed.py first.")
            return

        self.stdout.write(f"Simulating live events for {len(vehicles)} vehicles...")
        counter = 0

        while True:
            vehicle = random.choice(vehicles)
            speed = random.uniform(0, 120)
            severity = 'normal'
            event_type = 'normal'
            description = ''

            # inject critical event every 5 events
            if counter % 5 == 0:
                event_type = random.choice(['collision_warning', 'hard_braking', 'emergency_stop'])
                severity = 'critical'
                speed = random.uniform(0, 30)
                description = f"Critical event: {event_type.replace('_', ' ')}"

            event = VehicleEvent.objects.create(
                vehicle=vehicle,
                event_type=event_type,
                speed=round(speed, 1),
                latitude=37.4419 + random.uniform(-0.05, 0.05),
                longitude=-122.1430 + random.uniform(-0.05, 0.05),
                severity=severity,
                description=description,
                timestamp=datetime.now(timezone.utc)
            )

            broadcast_event(vehicle.id, event)
            self.stdout.write(f"[{vehicle.vin}] {event_type} speed={event.speed} severity={severity}")

            counter += 1
            time.sleep(0.5)