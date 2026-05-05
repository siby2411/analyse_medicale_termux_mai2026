#!/usr/bin/env python
import os
import django
import random
from datetime import date, timedelta, datetime, time
from decimal import Decimal
from django.db import IntegrityError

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
from django.db.models import Sum, Count
from django.utils import timezone

User = get_user_model()

def create_presences():
    print("\n" + "="*50)
    print("CRÉATION DES PRÉSENCES DU PERSONNEL")
    print("="*50)
    
    personnels = list(User.objects.filter(role__in=['biologiste', 'technicien', 'secretaire']))
    
    if not personnels:
        print("⚠️  Pas de personnel pour créer des présences")
        return
    
    created_count = 0
    skipped_count = 0
    
    for i in range(30):  # 30 derniers jours
        jour = date.today() - timedelta(days=i)
        for personnel in personnels:
            try:
                # Vérifier si une présence existe déjà
                if Presence.objects.filter(personnel=personnel, date=jour).exists():
                    skipped_count += 1
                    continue
                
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
                
            except IntegrityError:
                skipped_count += 1
                continue
    
    print(f"✅ {created_count} nouvelles présences créées")
    print(f"⏭️  {skipped_count} présences déjà existantes ignorées")
    print(f"Total présences dans la base: {Presence.objects.count()}")

# ... (les autres fonctions restent identiques)

if __name__ == "__main__":
    print("\n" + "="*60)
    print("PEUPLEMENT COMPLET DE LA BASE DE DONNÉES - LABORATOIRE MÉDICAL")
    print("="*60)
    
    # Appeler les autres fonctions (à copier depuis le script précédent)
    # ...
    
    create_presences()
    
    print("\n" + "="*60)
    print("PEUPLEMENT TERMINÉ AVEC SUCCÈS !")
    print("="*60)
