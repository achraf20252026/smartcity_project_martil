# irrigation/models.py
from django.db import models

class SensorData(models.Model):
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name="Date et Heure")
    temperature = models.FloatField(verbose_name="Température (°C)")
    humidity = models.FloatField(verbose_name="Humidité (%)")
    pressure = models.FloatField(verbose_name="Pression (hPa)")
    luminosity = models.FloatField(verbose_name="Luminosité (lux)")
    rain_quantity = models.FloatField(verbose_name="Quantité de pluie (mm)")

    def __str__(self):
        return f"Données du {self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}"

    class Meta:
        verbose_name = "Donnée de capteur"
        verbose_name_plural = "Données des capteurs"
        ordering = ['-timestamp'] # Toujours trier par le plus récent