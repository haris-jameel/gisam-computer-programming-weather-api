from django.urls import path
from .views import (
    RegisterAPIView, LoginAPIView, CurrentWeatherAPIView, ForecastAPIView,
    SaveFavoriteCityAPIView, ListFavoritesAPIView, RemoveFavoriteCityAPIView,
    WeatherAlertsAPIView, HealthCheckAPIView
)
from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns = [
    path('auth/register/', RegisterAPIView.as_view(), name='register'),
    path('auth/login/', LoginAPIView.as_view(), name='login'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    path('weather/current/', CurrentWeatherAPIView.as_view(), name='current_weather'),
    path('weather/forecast/', ForecastAPIView.as_view(), name='forecast'),

    path('favorites/', SaveFavoriteCityAPIView.as_view(), name='save_favorite'),
    path('favorites/list/', ListFavoritesAPIView.as_view(), name='list_favorites'),
    path('favorites/<int:pk>/', RemoveFavoriteCityAPIView.as_view(), name='remove_favorite'),

    path('weather/alerts/', WeatherAlertsAPIView.as_view(), name='alerts'),
    path('health/', HealthCheckAPIView.as_view(), name='health'),
]
