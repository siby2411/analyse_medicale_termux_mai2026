#!/usr/bin/env python
import os
import django
import random
from datetime import date, timedelta, datetime, time
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'laboratoire_medical.settings')
django.setup()

from core.models import (
    User, Patient, MedecinPrescripteur, CategorieAnalyse, 
    Analyse, ParametreAnalyse, Fournisseur, Reactif, Equipement,
    Prelevement, AnalyseRealisee, ResultatAnalyse, CompteRendu,
    Facture, Paiement, RendezVous, Presence, ContratPersonnel,
    FeuillePaie, IndicateurPerformance, MouvementStock, ControleQualite
)
from django.contrib.auth import get_user_model
from django.db import IntegrityError
from django.utils import timezone

User = get_user_model()

def create_presences():
    print("\n" + "="*50)
    print("CRÉATION DES PRÉSENCES DU PERSONNEL")
    print("="*50)
    
    # Supprimer toutes les présences existantes
    ancien_count = Presence.objects.count()
    if ancien_count > 0:
        Presence.objects.all().delete()
        print(f"🗑️  {ancien_count} anciennes présences supprimées")
    
    personnels = list(User.objects.filter(role__in=['biologiste', 'technicien', 'secretaire']))
    
    if not personnels:
        print("⚠️  Pas de personnel pour créer des présences")
        return
    
    created_count = 0
    
    for i in range(30):  # 30 derniers jours
        jour = date.today() - timedelta(days=i)
        for personnel in personnels:
            heure_arrivee = time(random.randint(7, 9), random.choice([0, 15, 30, 45]))
            heure_depart = time(random.randint(16, 19), random.choice([0, 15, 30, 45]))
            
            Presence.objects.create(
                personnel=personnel,
                date=jour,
                heure_arrivee=heure_arrivee,
                heure_depart=heure_depart,
                present=random.random() > 0.1  # 10% d'absence
            )
            created_count += 1
    
    print(f"✅ {created_count} nouvelles présences créées")
    print(f"Total présences: {Presence.objects.count()}")

# Récupérer les autres fonctions du script précédent
# (create_users, create_patients, etc.)

if __name__ == "__main__":
    print("\n" + "="*60)
    print("PEUPLEMENT COMPLET - VERSION FINALE")
    print("="*60)
    
    # Appeler toutes les fonctions...
    create_presences()
    
    print("\n" + "="*60)
    print("✅ PEUPLEMENT TERMINÉ AVEC SUCCÈS !")
    print("="*60)
