from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import *

class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'matricule', 'is_staff')
    list_filter = ('role', 'is_staff')
    fieldsets = UserAdmin.fieldsets + (
        ('Informations professionnelles', {'fields': ('role', 'phone', 'adresse', 'matricule', 'photo')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Informations professionnelles', {'fields': ('role', 'phone', 'adresse')}),
    )

admin.site.register(User, CustomUserAdmin)

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('code_patient', 'user', 'date_naissance', 'assurance')
    search_fields = ('code_patient', 'user__first_name', 'user__last_name')
    readonly_fields = ('code_patient',)

@admin.register(MedecinPrescripteur)
class MedecinPrescripteurAdmin(admin.ModelAdmin):
    list_display = ('nom', 'prenom', 'specialite', 'hopital', 'actif')
    list_filter = ('specialite', 'actif')

@admin.register(CategorieAnalyse)
class CategorieAnalyseAdmin(admin.ModelAdmin):
    list_display = ('nom',)

@admin.register(Analyse)
class AnalyseAdmin(admin.ModelAdmin):
    list_display = ('code_analyse', 'nom', 'categorie', 'prix', 'statut')
    list_filter = ('categorie', 'type_prelevement', 'statut')
    search_fields = ('code_analyse', 'nom')

@admin.register(ParametreAnalyse)
class ParametreAnalyseAdmin(admin.ModelAdmin):
    list_display = ('analyse', 'nom', 'unite', 'valeur_min', 'valeur_max')
    list_filter = ('analyse',)

@admin.register(Prelevement)
class PrelevementAdmin(admin.ModelAdmin):
    list_display = ('id', 'patient', 'date_prelevement', 'statut')
    list_filter = ('statut', 'date_prelevement')

@admin.register(AnalyseRealisee)
class AnalyseRealiseeAdmin(admin.ModelAdmin):
    list_display = ('prelevement', 'analyse', 'statut', 'date_debut', 'date_fin')
    list_filter = ('statut',)

@admin.register(ResultatAnalyse)
class ResultatAnalyseAdmin(admin.ModelAdmin):
    list_display = ('analyse_realisee', 'parametre', 'valeur', 'interpretation')
    list_filter = ('interpretation',)

@admin.register(CompteRendu)
class CompteRenduAdmin(admin.ModelAdmin):
    list_display = ('analyse_realisee', 'biologiste', 'date_redaction', 'signe')
    list_filter = ('signe',)

@admin.register(Facture)
class FactureAdmin(admin.ModelAdmin):
    list_display = ('numero_facture', 'patient', 'date_emission', 'total_ttc', 'reglee')
    list_filter = ('reglee', 'prise_en_charge_assurance')

@admin.register(Paiement)
class PaiementAdmin(admin.ModelAdmin):
    list_display = ('facture', 'montant', 'mode', 'date_paiement')
    list_filter = ('mode',)

@admin.register(Fournisseur)
class FournisseurAdmin(admin.ModelAdmin):
    list_display = ('nom', 'telephone', 'email')

@admin.register(Reactif)
class ReactifAdmin(admin.ModelAdmin):
    list_display = ('code_reactif', 'nom', 'stock_actuel', 'stock_minimum', 'date_expiration')
    list_filter = ('categorie',)

@admin.register(MouvementStock)
class MouvementStockAdmin(admin.ModelAdmin):
    list_display = ('reactif', 'type', 'quantite', 'date')

@admin.register(Equipement)
class EquipementAdmin(admin.ModelAdmin):
    list_display = ('nom', 'type', 'statut', 'prochaine_maintenance')
    list_filter = ('type', 'statut')

@admin.register(ControleQualite)
class ControleQualiteAdmin(admin.ModelAdmin):
    list_display = ('analyse', 'date_controle', 'type_controle', 'resultat')
    list_filter = ('resultat',)

@admin.register(RendezVous)
class RendezVousAdmin(admin.ModelAdmin):
    list_display = ('date', 'heure_debut', 'patient', 'statut')
    list_filter = ('statut', 'date')

@admin.register(Presence)
class PresenceAdmin(admin.ModelAdmin):
    list_display = ('personnel', 'date', 'heure_arrivee', 'heure_depart', 'present')
    list_filter = ('date', 'present')

@admin.register(ContratPersonnel)
class ContratPersonnelAdmin(admin.ModelAdmin):
    list_display = ('personnel', 'type_contrat', 'date_debut', 'salaire_base', 'actif')
    list_filter = ('type_contrat', 'actif')

@admin.register(FeuillePaie)
class FeuillePaieAdmin(admin.ModelAdmin):
    list_display = ('personnel', 'mois', 'annee', 'total_brut', 'total_net', 'statut')
    list_filter = ('statut', 'mois', 'annee')
