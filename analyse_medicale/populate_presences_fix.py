#!/usr/bin/env python
import os
import django
import random
from datetime import date, timedelta, time

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'laboratoire_medical.settings')
django.setup()

from core.models import User, Presence
from django.db import transaction

def fix_presences():
    print("\n" + "="*50)
    print("CORRECTION DES PRÉSENCES")
    print("="*50)
    
    with transaction.atomic():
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
    with transaction.atomic():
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
                    present=random.random() > 0.1
                )
                created_count += 1
    
    print(f"✅ {created_count} nouvelles présences créées")
    print(f"Total présences: {Presence.objects.count()}")

if __name__ == "__main__":
    fix_presences()
