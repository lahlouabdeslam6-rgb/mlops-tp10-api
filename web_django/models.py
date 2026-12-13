from django.db import models


class Verification(models.Model):
    id_requete = models.CharField(max_length=8, unique=True)
    probabilite = models.FloatField()
    fraude = models.BooleanField()
    version_modele = models.CharField(max_length=20)
    cree = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.id_requete
