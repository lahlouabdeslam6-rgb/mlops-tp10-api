from django.contrib import admin

from .models import Verification


@admin.register(Verification)
class VerificationAdmin(admin.ModelAdmin):
    list_display = ("id_requete", "probabilite", "fraude", "version_modele", "cree")
    search_fields = ("id_requete",)
