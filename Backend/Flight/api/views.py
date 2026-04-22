from django.shortcuts import render
from rest_framework import viewsets
from .models import Flight, Booking
from .serializers import FlightSerializer, BookingSerializer
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework.decorators import action
from rest_framework import generics
import requests

# Create your views here.
class FlightListView(generics.ListAPIView):
    serializer_class = FlightSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # For now, return empty queryset since we're using API
        return Flight.objects.none()

    def list(self, request, *args, **kwargs):
        # AviationStack API example
        api_key = 'ff8ba91940bbe378a99441cfb97e980d'  # Replace with your actual API key
        url = f'https://api.aviationstack.com/v1/flights?access_key={api_key}'
        
        # Add query params if provided
        dep_iata = request.query_params.get('dep_iata')
        arr_iata = request.query_params.get('arr_iata')
        if dep_iata:
            url += f'&dep_iata={dep_iata}'
        if arr_iata:
            url += f'&arr_iata={arr_iata}'
        
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            flights = data.get('data', [])
            # Transform API data to match serializer
            transformed_flights = []
            for flight in flights:
                transformed_flights.append({
                    'flight_number': flight.get('flight', {}).get('iata', ''),
                    'airline': flight.get('airline', {}).get('name', ''),
                    'departure_city': flight.get('departure', {}).get('airport', ''),
                    'arrival_city': flight.get('arrival', {}).get('airport', ''),
                    'departure_time': flight.get('departure', {}).get('scheduled', ''),
                    'arrival_time': flight.get('arrival', {}).get('scheduled', ''),
                    'price': 100.00,  # Placeholder, as API doesn't provide prices
                    'seats_available': 50  # Placeholder
                })
            serializer = self.get_serializer(transformed_flights, many=True)
            return Response(serializer.data)
        else:
            return Response({'error': 'Failed to fetch flights'}, status=response.status_code)

class FlightDetailView(generics.RetrieveAPIView):
    queryset = Flight.objects.all()
    serializer_class = FlightSerializer
    permission_classes = [IsAuthenticated]

class BookingCreateView(generics.CreateAPIView):
    queryset = Booking.objects.all()
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class BookingListView(generics.ListAPIView):
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Booking.objects.filter(user=self.request.user)