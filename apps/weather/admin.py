from django.contrib import admin
from .models import FavoriteCity
@admin.register(FavoriteCity)
class FavoriteCityAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'city_name', 'country', 'created_at')
    search_fields = ('city_name', 'user__username')
