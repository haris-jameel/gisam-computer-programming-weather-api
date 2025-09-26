from django.db import models
from django.conf import settings
class FavoriteCity(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='favorite_cities')
    city_name = models.CharField(max_length=200)
    country = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        unique_together = ('user', 'city_name')
    def __str__(self):
        return f"{self.city_name} ({self.user.username})"
