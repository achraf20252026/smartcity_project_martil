# hydroblock/models.py
from django.db import models
from django.contrib.auth.models import User
from django.db.models import Sum

class HydroUserProfile(models.Model):
    """ Profil lié à un utilisateur pour stocker son statut et ses préférences. """
    class UserStatus(models.TextChoices):
        BRONZE = 'BRONZE', 'Bronze'
        SILVER = 'SILVER', 'Argent'
        GOLD = 'GOLD', 'Or'
        PLATINUM = 'PLATINUM', 'Platine'

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=10, choices=UserStatus.choices, default=UserStatus.BRONZE)
    
    def __str__(self):
        return f"Profil de {self.user.username} - Statut: {self.get_status_display()}"

    def update_status(self):
        """ Logique pour mettre à jour le statut de l'utilisateur. """
        # Exemple simple : basé sur le ratio recyclage/consommation des 30 derniers jours
        total_data = WaterData.objects.filter(user_profile=self).aggregate(
            total_consumed=Sum('consumption_liters'),
            total_recycled=Sum('recycled_liters')
        )
        consumed = total_data.get('total_consumed') or 1 # éviter division par 0
        recycled = total_data.get('total_recycled') or 0
        
        ratio = (recycled / consumed) * 100
        
        if ratio > 75:
            self.status = self.UserStatus.PLATINUM
        elif ratio > 50:
            self.status = self.UserStatus.GOLD
        elif ratio > 25:
            self.status = self.UserStatus.SILVER
        else:
            self.status = self.UserStatus.BRONZE
        self.save()


class WaterData(models.Model):
    """ Stocke les données de consommation et de recyclage d'eau. """
    user_profile = models.ForeignKey(HydroUserProfile, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)
    consumption_liters = models.FloatField(verbose_name="Consommation (L)")
    recycled_liters = models.FloatField(verbose_name="Eau recyclée (L)")
    humidity_percentage = models.FloatField(verbose_name="Humidité (%)")

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"Données pour {self.user_profile.user.username} le {self.timestamp.strftime('%Y-%m-%d')}"