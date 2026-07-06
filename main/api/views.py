import requests
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import ObHavoSerializer

class UserListAPIView(APIView):
    def get(self, request):
        url = 'https://dummyjson.com/users'
        try:
            resp = requests.get(url, timeout=10)
            resp.raise_for_status()
        except requests.RequestException:
            return Response({'error': "Tashqi API bilan bog'lanib bo'lmadi"}, status=status.HTTP_502_BAD_GATEWAY)

        data = resp.json().get('users', [])
        result = [
            {
                'id': u['id'],
                'full_name': f"{u['firstName']} {u['lastName']}",
                'username': u['username'],
                'email': u['email'],
                'city': u['address']['city'],
                'company': u['company']['name'],
            }
            for u in data
        ]

        city = request.query_params.get('city')
        if city:
            result = [u for u in result if u['city'].lower() == city.lower()]

        return Response(result, status=status.HTTP_200_OK)


class UserDetailAPIView(APIView):
    def get(self, request, user_id):
        url = f'https://dummyjson.com/users/{user_id}'
        try:
            resp = requests.get(url, timeout=10)
            if resp.status_code == 404:
                return Response({'error': 'Foydalanuvchi topilmadi'}, status=status.HTTP_404_NOT_FOUND)
            resp.raise_for_status()
        except requests.RequestException:
            return Response({'error': "Tashqi API bilan bog'lanib bo'lmadi"}, status=status.HTTP_502_BAD_GATEWAY)

        u = resp.json()
        if not u or 'id' not in u:
            return Response({'error': 'Foydalanuvchi topilmadi'}, status=status.HTTP_404_NOT_FOUND)

        result = {
            'id': u['id'],
            'full_name': f"{u['firstName']} {u['lastName']}",
            'username': u['username'],
            'email': u['email'],
            'city': u['address']['city'],
            'company': u['company']['name'],
        }
        return Response(result, status=status.HTTP_200_OK)


class ObHavoAPIView(APIView):
    def get(self, request):
        lat = request.query_params.get('lat')
        lon = request.query_params.get('lon')

        if not lat or not lon:
            return Response({'xato': 'lat va lon parametrlari kerak'}, status=status.HTTP_400_BAD_REQUEST)

        url = 'https://api.open-meteo.com/v1/forecast'
        params = {
            'latitude': lat,
            'longitude': lon,
            'current': 'temperature_2m,relative_humidity_2m,wind_speed_10m',
            'timezone': 'auto',
        }

        try:
            resp = requests.get(url, params=params, timeout=10)
            resp.raise_for_status()
        except requests.RequestException:
            return Response({'xato': 'Ob-havo API ishlamadi'}, status=status.HTTP_502_BAD_GATEWAY)

        cur = resp.json()['current']
        malumot = {
            'harorat': cur['temperature_2m'],
            'namlik': cur['relative_humidity_2m'],
            'shamol': cur['wind_speed_10m'],
            'vaqt': cur['time'],
        }

        serializer = ObHavoSerializer(malumot)
        return Response(serializer.data, status=status.HTTP_200_OK)