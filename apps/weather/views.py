from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import UserSerializer, FavoriteCitySerializer
from .models import FavoriteCity
from .services.openweather import get_current_weather_by_city, get_forecast_by_city
from .exceptions import ExternalAPIError, ExternalAPIResponseError
from django.shortcuts import get_object_or_404
import logging
logger = logging.getLogger(__name__)
class RegisterAPIView(generics.CreateAPIView):
    serializer_class = UserSerializer
    permission_classes = (permissions.AllowAny,)
class LoginAPIView(TokenObtainPairView):
    permission_classes = (permissions.AllowAny,)
class CurrentWeatherAPIView(APIView):
    permission_classes = (permissions.AllowAny,)
    def get(self, request):
        city = request.query_params.get('city')
        if not city:
            return Response({'detail': 'city query param required'}, status=400)
        try:
            data = get_current_weather_by_city(city)
        except ExternalAPIError as exc:
            logger.exception('External API network error')
            return Response({'detail': 'External API network error'}, status=503)
        except ExternalAPIResponseError as exc:
            logger.exception('External API responded with error')
            return Response({'detail': str(exc)}, status=502)
        return Response(data)
class ForecastAPIView(APIView):
    permission_classes = (permissions.AllowAny,)
    def get(self, request):
        city = request.query_params.get('city')
        if not city:
            return Response({'detail': 'city query param required'}, status=400)
        try:
            data = get_forecast_by_city(city)
        except ExternalAPIError:
            return Response({'detail': 'External API network error'}, status=503)
        except ExternalAPIResponseError as exc:
            return Response({'detail': str(exc)}, status=502)
        return Response(data)
class SaveFavoriteCityAPIView(generics.CreateAPIView):
    serializer_class = FavoriteCitySerializer
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        fav, created = FavoriteCity.objects.get_or_create(
            user=request.user,
            city_name=serializer.validated_data['city_name'],
            defaults={'country': serializer.validated_data.get('country')}
        )
        return Response(FavoriteCitySerializer(fav).data, status=201 if created else 200)
class ListFavoritesAPIView(APIView):
    def get(self, request):
        favs = FavoriteCity.objects.filter(user=request.user)
        out = []
        for f in favs:
            try:
                weather = get_current_weather_by_city(f.city_name)
            except Exception:
                weather = {'detail': 'could not fetch weather for this city'}
            out.append({'favorite': FavoriteCitySerializer(f).data, 'weather': weather})
        return Response(out)
class RemoveFavoriteCityAPIView(APIView):
    def delete(self, request, pk):
        fav = get_object_or_404(FavoriteCity, pk=pk, user=request.user)
        fav.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
class WeatherAlertsAPIView(APIView):
    permission_classes = (permissions.IsAuthenticatedOrReadOnly,)
    def get(self, request):
        city = request.query_params.get('city')
        if not city:
            return Response({'detail': 'city query param required'}, status=400)
        try:
            data = get_current_weather_by_city(city)
        except Exception:
            return Response({'detail': 'could not reach OpenWeather'}, status=503)
        alerts = []
        main = data.get('main', {})
        weather_list = data.get('weather', [])
        temp = main.get('temp')
        if temp is not None and temp > 35:
            alerts.append('High temperature alert')
        if any('rain' in (w.get('main') or '').lower() for w in weather_list):
            alerts.append('Rain expected')
        return Response({'city': city, 'alerts': alerts})
class HealthCheckAPIView(APIView):
    permission_classes = (permissions.AllowAny,)
    def get(self, request):
        return Response({'status': 'ok'})
