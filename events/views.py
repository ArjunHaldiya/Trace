from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Count, Max, Q
from django.http import HttpResponse
from django.utils.dateparse import parse_datetime
from datetime import timedelta
from .models import Vehicle, VehicleEvent
from .serializer import VehicleSerializer, VehicleEventSerializer
import csv
from collections import defaultdict
from django.shortcuts import render
# Create your views here.

class VehicleViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = VehicleSerializer

    def get_queryset(self):
        return Vehicle.objects.annotate(
            event_count = Count('events'),
            anomaly_counts = Count('events', filter=Q(events__severity='critical')),
            last_seen= Max('events__timestamp')
        )
    @action(detail=True, methods=['get'])
    def events(self, requests, pk=None):
        vehicle = self.get_object()
        queryset = vehicle.events.all()

        start = requests.query_params.get('start')
        end = requests.query_params.get('end')

        if start:
            queryset = queryset.filter(timestamp__gte=start)
        if end:
            queryset = queryset.filter(timestamp__lte=end)

        serializer = VehicleEventSerializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail = True, methods=['get'])
    def anomalies(self, request, pk=None):
        vehicle = self.get_object()
        critical_events = vehicle.events.filter(severity='critical')
        serializer = VehicleEventSerializer(critical_events, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def summary(self, request, pk=None):
        vehicle = self.get_object()
        events = vehicle.events.all()
        return Response({
            'vehicle_id' : vehicle.id,
            'vin' : vehicle.vin,
            'total_events' : events.count(),
            'anomaly_count' : events.filter(severity='critical').count(),
            'max_speed' : max((e.speed for e in events), default = 0),
            'first_seen' : events.last().timestamp if events.exists() else None,
            'last_seen' : events.first().timestamp if events.exists() else None,
        })
    
    @action(detail=True, methods=['get'])
    def export(self, request, pk=None):
        vehicle = self.get_object()
        events = vehicle.events.all()
        response = HttpResponse(content_type = 'text/csv')
        response['Content-Disposition'] = f'attachment: filename = "vehicle_{vehicle.vin}_events.csv"'

        writer = csv.writer(response)

        writer.writerow(['timestamp', 'event_type', 'speed', 'latitude', 'longitude', 'serverity', 'description'])

        for event in events:
            writer.writerow([event.timestamp, event.event_type, event.speed, event.latitude, event.longitude, event.severity, event.description])

        return response
    
    @action(detail = True, methods=['get'])
    def incident(self, request, pk=None):
        vehicle = self.get_object()

        timestamp = request.query_params.get('timestamp')
        if not timestamp:
            return Response({"error" : "timestamp query param required"}, status=400)
        
        pivot = parse_datetime(timestamp)
        if not pivot:
            return Response({"error" : "invalid timestamp format"}, status=400)
        
        window_start = pivot - timedelta(minutes=5)
        window_end = pivot + timedelta(minutes=5)

        events = vehicle.events.filter(
            timestamp__gte=window_start,
            timestamp__lte=window_end
        ).order_by('timestamp')

        critical_events = events.filter(severity='critical')

        serializer = VehicleEventSerializer(events, many=True)
        return Response({
            "vehicle_id": vehicle.id,
            "vin": vehicle.vin,
            "pivot": timestamp,
            "window_start": window_start,
            "window_end": window_end,
            "total_events": events.count(),
            "critical_count": critical_events.count(),
            "events": serializer.data
        })
    
    @action(detail=True, methods=['get'])
    def heatmap(self, request, pk=None):
        vehicle=self.get_object()
        events=vehicle.events.all()

        data = defaultdict(lambda: {"critical" : 0, "high" : 0, "normal": 0, "low" : 0})

        for event in events:
            hour = event.timestamp.hour
            severity = event.severity
            data[hour][severity] +=1

        result = []
        for hour in range(24):
            result.append({
                "hour" : hour,
                "label" : f"{str(hour).zfill(2)}:00",
                "critical" : data[hour]["critical"],
                "high": data[hour]["high"],
                "normal" : data[hour]["normal"],
                "low": data[hour]["low"],
            })
        
        return Response(result)