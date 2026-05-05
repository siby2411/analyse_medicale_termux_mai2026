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
from django.db.models import Sum, Count
from django.utils import timezone

User = get_user_model()

def make_aware(dt):
    """Convertit une datetime naive en datetime aware"""
    if dt and timezone.is_naive(dt):
        return timezone.make_aware(dt)
    return dt

def create_users():
    print("\n" + "="*50)
    print("CRÉATION DES UTILISATEURS")
    print("="*50)
    
    # Admin
    if not User.objects.filter(username='admin').exists():
        User.objects.create_superuser(
            username='admin',
            email='admin@laboratoire.sn',
            password='admin123',
            first_name='Admin',
            last_name='System',
            role='admin'
        )
        print("✅ Admin créé")
    
    # Biologistes
    biologistes = [
        {'first_name': 'Moussa', 'last_name': 'Diop', 'phone': '77 123 45 67', 'email': 'moussa.diop@labo.sn'},
        {'first_name': 'Aïcha', 'last_name': 'Fall', 'phone': '78 234 56 78', 'email': 'aicha.fall@labo.sn'},
        {'first_name': 'Omar', 'last_name': 'Sow', 'phone': '76 345 67 89', 'email': 'omar.sow@labo.sn'},
    ]
    
    for bio in biologistes:
        username = f"{bio['first_name'].lower()}.{bio['last_name'].lower()}"
        if not User.objects.filter(username=username).exists():
            user = User.objects.create_user(
                username=username,
                email=bio['email'],
                password='bio123',
                first_name=bio['first_name'],
                last_name=bio['last_name'],
                phone=bio['phone'],
                role='biologiste'
            )
            print(f"✅ Biologiste: {bio['first_name']} {bio['last_name']}")
    
    # Techniciens
    techniciens = [
        {'first_name': 'Papa', 'last_name': 'Sarr', 'phone': '77 456 78 90', 'email': 'papa.sarr@labo.sn'},
        {'first_name': 'Mariama', 'last_name': 'Gueye', 'phone': '78 567 89 01', 'email': 'mariama.gueye@labo.sn'},
        {'first_name': 'Cheikh', 'last_name': 'Diouf', 'phone': '76 678 90 12', 'email': 'cheikh.diouf@labo.sn'},
        {'first_name': 'Aminata', 'last_name': 'Cissé', 'phone': '70 789 01 23', 'email': 'aminata.cisse@labo.sn'},
        {'first_name': 'Rokhaya', 'last_name': 'Faye', 'phone': '77 890 12 34', 'email': 'rokhaya.faye@labo.sn'},
    ]
    
    for tech in techniciens:
        username = f"{tech['first_name'].lower()}.{tech['last_name'].lower()}"
        if not User.objects.filter(username=username).exists():
            user = User.objects.create_user(
                username=username,
                email=tech['email'],
                password='tech123',
                first_name=tech['first_name'],
                last_name=tech['last_name'],
                phone=tech['phone'],
                role='technicien'
            )
            print(f"✅ Technicien: {tech['first_name']} {tech['last_name']}")
    
    # Secrétaires
    secretaires = [
        {'first_name': 'Fatou', 'last_name': 'Ndiaye', 'phone': '77 901 23 45', 'email': 'fatou.ndiaye@labo.sn'},
        {'first_name': 'Ndèye', 'last_name': 'Thiam', 'phone': '78 012 34 56', 'email': 'ndeye.thiam@labo.sn'},
    ]
    
    for sec in secretaires:
        username = f"{sec['first_name'].lower()}.{sec['last_name'].lower()}"
        if not User.objects.filter(username=username).exists():
            user = User.objects.create_user(
                username=username,
                email=sec['email'],
                password='sec123',
                first_name=sec['first_name'],
                last_name=sec['last_name'],
                phone=sec['phone'],
                role='secretaire'
            )
            print(f"✅ Secrétaire: {sec['first_name']} {sec['last_name']}")


def create_patients():
    print("\n" + "="*50)
    print("CRÉATION DES PATIENTS")
    print("="*50)
    
    patients_data = [
        {'first_name': 'Abdoulaye', 'last_name': 'Diallo', 'phone': '77 111 22 33', 'email': 'abdoulaye.diallo@email.sn', 
         'naissance': date(1985, 3, 15), 'sexe': 'M', 'assurance': 'IPM', 'profession': 'Enseignant'},
        {'first_name': 'Maimouna', 'last_name': 'Ndiaye', 'phone': '78 222 33 44', 'email': 'maimouna.ndiaye@email.sn',
         'naissance': date(1990, 7, 22), 'sexe': 'F', 'assurance': 'CSS', 'profession': 'Infirmière'},
        {'first_name': 'Serigne', 'last_name': 'Fall', 'phone': '76 333 44 55', 'email': 'serigne.fall@email.sn',
         'naissance': date(1978, 11, 5), 'sexe': 'M', 'assurance': 'SUNU', 'profession': 'Commerçant'},
        {'first_name': 'Awa', 'last_name': 'Dieng', 'phone': '70 444 55 66', 'email': 'awa.dieng@email.sn',
         'naissance': date(1982, 9, 18), 'sexe': 'F', 'assurance': 'Privée', 'profession': 'Avocate'},
        {'first_name': 'Bamba', 'last_name': 'Sow', 'phone': '77 555 66 77', 'email': 'bamba.sow@email.sn',
         'naissance': date(1965, 5, 30), 'sexe': 'M', 'assurance': 'IPM', 'profession': 'Fonctionnaire'},
        {'first_name': 'Fatim', 'last_name': 'Sall', 'phone': '78 666 77 88', 'email': 'fatim.sall@email.sn',
         'naissance': date(1995, 2, 10), 'sexe': 'F', 'assurance': 'CSS', 'profession': 'Étudiante'},
        {'first_name': 'Ibrahima', 'last_name': 'Gueye', 'phone': '76 777 88 99', 'email': 'ibrahima.gueye@email.sn',
         'naissance': date(1972, 12, 25), 'sexe': 'M', 'assurance': 'SUNU', 'profession': 'Chauffeur'},
        {'first_name': 'Ndeye', 'last_name': 'Thiam', 'phone': '70 888 99 00', 'email': 'ndeye.thiam@email.sn',
         'naissance': date(1988, 8, 8), 'sexe': 'F', 'assurance': 'Privée', 'profession': 'Coiffeuse'},
        {'first_name': 'Ousmane', 'last_name': 'Diagne', 'phone': '77 999 00 11', 'email': 'ousmane.diagne@email.sn',
         'naissance': date(1960, 4, 12), 'sexe': 'M', 'assurance': 'IPM', 'profession': 'Retraité'},
        {'first_name': 'Ramatoulaye', 'last_name': 'Ba', 'phone': '78 101 12 13', 'email': 'ramatoulaye.ba@email.sn',
         'naissance': date(1992, 6, 28), 'sexe': 'F', 'assurance': 'CSS', 'profession': 'Comptable'},
        {'first_name': 'Samba', 'last_name': 'Kane', 'phone': '76 121 13 14', 'email': 'samba.kane@email.sn',
         'naissance': date(1980, 1, 19), 'sexe': 'M', 'assurance': 'SUNU', 'profession': 'Ingénieur'},
        {'first_name': 'Yacine', 'last_name': 'Faye', 'phone': '70 141 14 15', 'email': 'yacine.faye@email.sn',
         'naissance': date(1975, 10, 3), 'sexe': 'F', 'assurance': 'Privée', 'profession': 'Médecin'},
    ]
    
    created_count = 0
    for p in patients_data:
        username = f"pat_{p['first_name'].lower()}.{p['last_name'].lower()}"
        if not User.objects.filter(username=username).exists():
            user = User.objects.create_user(
                username=username,
                email=p['email'],
                password='patient123',
                first_name=p['first_name'],
                last_name=p['last_name'],
                phone=p['phone'],
                role='patient'
            )
            user.set_unusable_password()
            user.save()
            
            Patient.objects.create(
                user=user,
                date_naissance=p['naissance'],
                lieu_naissance='Dakar',
                sexe=p['sexe'],
                groupe_sanguin=random.choice(['A+', 'A-', 'B+', 'B-', 'O+', 'O-', 'AB+', 'AB-']),
                allergies=random.choice(['Aucune', 'Pénicilline', 'Iode', 'Latex', 'Arachide']),
                antecedent_medicaux=random.choice(['', 'HTA', 'Diabète', 'Asthme', 'Drépanocytose']),
                medecin_traitant=f"Dr. {random.choice(['Diop', 'Fall', 'Ndiaye', 'Sow'])}",
                assurance=p['assurance'],
                profession=p['profession']
            )
            created_count += 1
            print(f"✅ Patient {p['first_name']} {p['last_name']} créé")
    
    print(f"Total patients créés: {created_count}")
    print(f"Total patients dans la base: {Patient.objects.count()}")


def create_medecins():
    print("\n" + "="*50)
    print("CRÉATION DES MÉDECINS PRESCRIPTEURS")
    print("="*50)
    
    medecins_data = [
        {'nom': 'Diop', 'prenom': 'Mamadou', 'specialite': 'Généraliste', 'hopital': 'Hôpital Principal de Dakar'},
        {'nom': 'Fall', 'prenom': 'Aminata', 'specialite': 'Pédiatre', 'hopital': 'Hôpital pour Enfants Albert Royer'},
        {'nom': 'Ndiaye', 'prenom': 'Oumar', 'specialite': 'Cardiologue', 'hopital': 'Institut de Cardiologie'},
        {'nom': 'Sow', 'prenom': 'Fatou', 'specialite': 'Gynécologue', 'hopital': 'Centre de Santé G'},
        {'nom': 'Ba', 'prenom': 'Ibrahima', 'specialite': 'Interniste', 'hopital': 'Hôpital Général de Grand Yoff'},
        {'nom': 'Gueye', 'prenom': 'Moussa', 'specialite': 'Néphrologue', 'hopital': 'Hôpital Aristide Le Dantec'},
        {'nom': 'Cissé', 'prenom': 'Awa', 'specialite': 'Endocrinologue', 'hopital': 'Clinique de la Madeleine'},
        {'nom': 'Thiam', 'prenom': 'Cheikh', 'specialite': 'Rhumatologue', 'hopital': 'Hôpital Militaire de Ouakam'},
    ]
    
    created_count = 0
    for m in medecins_data:
        med, created = MedecinPrescripteur.objects.get_or_create(
            nom=m['nom'],
            prenom=m['prenom'],
            defaults={
                'specialite': m['specialite'],
                'numero_ordre': f"ORD{random.randint(1000,9999)}",
                'telephone': f"77{random.randint(100,999)}{random.randint(10,99)}{random.randint(10,99)}",
                'email': f"{m['prenom'].lower()}.{m['nom'].lower()}@hopital.sn",
                'hopital': m['hopital'],
                'adresse': 'Dakar, Sénégal',
                'actif': True
            }
        )
        if created:
            created_count += 1
            print(f"✅ Dr. {m['prenom']} {m['nom']} - {m['specialite']}")
    
    print(f"Total médecins créés: {created_count}")
    print(f"Total médecins dans la base: {MedecinPrescripteur.objects.count()}")


def create_rendezvous():
    print("\n" + "="*50)
    print("CRÉATION DES RENDEZ-VOUS")
    print("="*50)
    
    patients = list(Patient.objects.all())
    medecins = list(MedecinPrescripteur.objects.all())
    analyses = list(Analyse.objects.filter(actif=True))
    
    if not patients or not analyses:
        print("⚠️  Pas assez de données pour créer des rendez-vous")
        return
    
    statuts = ['programme', 'confirme', 'termine', 'annule']
    created_count = 0
    
    for i in range(50):  # 50 rendez-vous
        jour = date.today() + timedelta(days=random.randint(-15, 30))
        heure = random.randint(8, 17)
        minute = random.choice([0, 15, 30, 45])
        
        patient = random.choice(patients)
        medecin = random.choice(medecins) if medecins and random.random() > 0.3 else None
        
        # Sélectionner 1 à 3 analyses
        nb_analyses = random.randint(1, 3)
        analyses_choisies = random.sample(analyses, min(nb_analyses, len(analyses)))
        
        rdv, created = RendezVous.objects.get_or_create(
            patient=patient,
            date=jour,
            heure_debut=time(heure, minute),
            defaults={
                'medecin_prescripteur': medecin,
                'heure_fin': time(heure + 1, minute),
                'statut': random.choice(statuts),
                'notes': random.choice(['', 'Patient à jeun', 'Venir avec ordonnance', 'Urgent']),
                'besoin_specifique': random.choice(['', 'Jeûne de 8h', 'Arrêt des anticoagulants', '']),
            }
        )
        
        if created:
            rdv.analyses.set(analyses_choisies)
            created_count += 1
            if created_count % 10 == 0:
                print(f"  {created_count} rendez-vous créés...")
    
    print(f"✅ {created_count} nouveaux rendez-vous créés")
    print(f"Total rendez-vous dans la base: {RendezVous.objects.count()}")


def create_prelevements():
    print("\n" + "="*50)
    print("CRÉATION DES PRÉLÈVEMENTS")
    print("="*50)
    
    patients = list(Patient.objects.all())
    medecins = list(MedecinPrescripteur.objects.all())
    analyses = list(Analyse.objects.filter(actif=True))
    techniciens = list(User.objects.filter(role='technicien'))
    
    if not patients or not analyses or not techniciens:
        print("⚠️  Pas assez de données pour créer des prélèvements")
        return
    
    statuts = ['effectue', 'effectue', 'effectue', 'programme']
    lieux = ['Laboratoire', 'Domicile', 'Clinique', 'Hôpital']
    created_count = 0
    
    for i in range(40):  # 40 prélèvements
        date_prel = timezone.now() - timedelta(days=random.randint(0, 60), 
                                                hours=random.randint(0, 12), 
                                                minutes=random.randint(0, 59))
        
        patient = random.choice(patients)
        technicien = random.choice(techniciens)
        medecin = random.choice(medecins) if medecins and random.random() > 0.3 else None
        
        # Sélectionner 2 à 5 analyses
        nb_analyses = random.randint(2, 5)
        analyses_choisies = random.sample(analyses, min(nb_analyses, len(analyses)))
        
        prelevement, created = Prelevement.objects.get_or_create(
            patient=patient,
            date_prelevement=date_prel,
            defaults={
                'medecin_prescripteur': medecin,
                'technicien': technicien,
                'lieu_prelevement': random.choice(lieux),
                'statut': random.choice(statuts),
                'observations': random.choice(['', 'Patient à jeun', 'Prélèvement difficile', '']),
                'code_barre': f"BAR{random.randint(10000,99999)}",
            }
        )
        
        if created:
            prelevement.analyses.set(analyses_choisies)
            created_count += 1
            
            # Créer les analyses réalisées
            for analyse in analyses_choisies:
                AnalyseRealisee.objects.create(
                    prelevement=prelevement,
                    analyse=analyse,
                    technicien=technicien,
                    statut='en_attente'
                )
            
            if created_count % 10 == 0:
                print(f"  {created_count} prélèvements créés...")
    
    print(f"✅ {created_count} nouveaux prélèvements créés")
    print(f"Total prélèvements dans la base: {Prelevement.objects.count()}")


def create_analyses_realisees():
    print("\n" + "="*50)
    print("TRAITEMENT DES ANALYSES RÉALISÉES")
    print("="*50)
    
    biologistes = list(User.objects.filter(role='biologiste'))
    analyses_realisees = AnalyseRealisee.objects.filter(statut='en_attente')
    
    if not biologistes or not analyses_realisees:
        print("⚠️  Pas assez de données pour traiter les analyses")
        return
    
    updated_count = 0
    for ar in analyses_realisees[:30]:  # Traiter les 30 premières en attente
        # Date de début
        date_debut = ar.prelevement.date_prelevement + timedelta(hours=random.randint(1, 24))
        
        # Durée de l'analyse (1-3 heures)
        duree = random.randint(1, 3)
        date_fin = date_debut + timedelta(hours=duree)
        
        ar.date_debut = date_debut
        ar.date_fin = date_fin
        ar.statut = random.choice(['valide', 'valide', 'valide', 'en_cours'])
        
        if ar.statut == 'valide':
            ar.biologiste_validateur = random.choice(biologistes)
            ar.date_validation = date_fin + timedelta(minutes=random.randint(30, 120))
        
        ar.save()
        updated_count += 1
        
        # Créer les résultats pour cette analyse
        parametres = ParametreAnalyse.objects.filter(analyse=ar.analyse)
        for param in parametres[:random.randint(1, 4)]:  # 1-4 paramètres
            if param.valeur_min and param.valeur_max:
                if random.random() > 0.8:  # 20% de chances d'être anormal
                    valeur = random.uniform(float(param.valeur_max) * 1.1, float(param.valeur_max) * 1.5)
                    interpretation = 'anormal'
                else:
                    valeur = random.uniform(float(param.valeur_min), float(param.valeur_max))
                    interpretation = 'normal'
            else:
                valeur = random.uniform(0, 100)
                interpretation = random.choice(['normal', 'anormal'])
            
            ResultatAnalyse.objects.create(
                analyse_realisee=ar,
                parametre=param,
                valeur=f"{valeur:.2f}",
                interpretation=interpretation,
                commentaire=random.choice(['', 'Dans les normes', 'À surveiller', '']) if interpretation == 'anormal' else ''
            )
        
        # Créer un compte rendu pour 70% des analyses validées
        if ar.statut == 'valide' and random.random() > 0.3:
            CompteRendu.objects.create(
                analyse_realisee=ar,
                biologiste=ar.biologiste_validateur,
                conclusion=random.choice([
                    "Résultats dans les limites de la normale.",
                    "Légère anomalie biologique à surveiller.",
                    "Présence d'une infection nécessitant traitement.",
                    "Bilan satisfaisant.",
                ]),
                recommandations=random.choice([
                    "Aucune",
                    "Contrôle dans 3 mois",
                    "Consultation spécialiste",
                    "Répéter l'analyse après traitement",
                ]),
                observations=random.choice(['', 'Patient asymptomatique', '']) if random.random() > 0.7 else '',
                signe=random.random() > 0.2
            )
        
        if updated_count % 10 == 0:
            print(f"  {updated_count} analyses traitées...")
    
    print(f"✅ {updated_count} analyses réalisées traitées")
    print(f"Total analyses réalisées: {AnalyseRealisee.objects.count()}")
    print(f"Total résultats: {ResultatAnalyse.objects.count()}")
    print(f"Total comptes rendus: {CompteRendu.objects.count()}")


def create_factures_paiements():
    print("\n" + "="*50)
    print("CRÉATION DES FACTURES ET PAIEMENTS")
    print("="*50)
    
    prelevements = list(Prelevement.objects.filter(statut='effectue'))
    secretaires = list(User.objects.filter(role='secretaire'))
    
    if not prelevements:
        print("⚠️  Pas assez de données pour créer des factures")
        return
    
    modes_paiement = ['especes', 'carte', 'cheque', 'virement', 'mobile_money']
    
    created_factures = 0
    created_paiements = 0
    
    for prelevement in prelevements[:20]:  # 20 prélèvements
        if hasattr(prelevement, 'factures') and prelevement.factures.exists():
            continue
        
        # Calculer le total des analyses
        analyses_realisees = AnalyseRealisee.objects.filter(prelevement=prelevement)
        total_ht = sum(ar.analyse.prix for ar in analyses_realisees if ar.analyse.prix)
        
        if total_ht == 0:
            continue
        
        tva = total_ht * Decimal('0.18')
        remise = Decimal(random.choice([0, 0, 0, 1000, 2000, 5000]))
        
        # Prise en charge assurance (30% des cas)
        prise_en_charge = random.random() > 0.7
        assurance = random.choice(['IPM', 'CSS', 'SUNU']) if prise_en_charge else ''
        montant_assurance = total_ht * Decimal('0.7') if prise_en_charge else 0
        
        facture = Facture.objects.create(
            patient=prelevement.patient,
            prelevement=prelevement,
            total_ht=total_ht,
            tva=tva,
            remise=remise,
            total_ttc=total_ht + tva - remise,
            montant_assurance=montant_assurance,
            prise_en_charge_assurance=prise_en_charge,
            assurance=assurance,
            date_echeance=date.today() + timedelta(days=15),
            notes=random.choice(['', 'Paiement comptant', 'Facture urgente', ''])
        )
        created_factures += 1
        
        # Paiements (70% des factures sont payées)
        if random.random() > 0.3:
            secretaire = random.choice(secretaires) if secretaires else None
            montant_paye = facture.total_ttc if random.random() > 0.2 else facture.total_ttc * Decimal('0.5')
            
            Paiement.objects.create(
                facture=facture,
                montant=montant_paye,
                mode=random.choice(modes_paiement),
                reference=f"REF{random.randint(1000,9999)}",
                commentaire=random.choice(['', 'Paiement partiel', 'Paiement complet', '']),
                encaisse_par=secretaire
            )
            created_paiements += 1
            
            # Si le montant payé couvre la totalité
            if montant_paye >= facture.total_ttc:
                facture.reglee = True
                facture.date_reglement = date.today()
                facture.save()
        
        if created_factures % 5 == 0:
            print(f"  {created_factures} factures créées...")
    
    print(f"✅ {created_factures} nouvelles factures créées")
    print(f"✅ {created_paiements} nouveaux paiements créés")
    print(f"Total factures: {Facture.objects.count()}")
    print(f"Total paiements: {Paiement.objects.count()}")


def create_presences():
    print("\n" + "="*50)
    print("CRÉATION DES PRÉSENCES DU PERSONNEL")
    print("="*50)
    
    personnels = list(User.objects.filter(role__in=['biologiste', 'technicien', 'secretaire']))
    
    if not personnels:
        print("⚠️  Pas de personnel pour créer des présences")
        return
    
    created_count = 0
    
    for i in range(30):  # 30 derniers jours
        jour = date.today() - timedelta(days=i)
        for personnel in personnels:
            # Vérifier si une présence existe déjà
            if not Presence.objects.filter(personnel=personnel, date=jour).exists():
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


def create_contrats_paie():
    print("\n" + "="*50)
    print("CRÉATION DES CONTRATS ET FEUILLES DE PAIE")
    print("="*50)
    
    personnels = list(User.objects.filter(role__in=['biologiste', 'technicien', 'secretaire']))
    
    if not personnels:
        print("⚠️  Pas de personnel pour créer des contrats")
        return
    
    types_contrat = ['CDI', 'CDD', 'STAGE']
    created_contrats = 0
    created_paie = 0
    
    for personnel in personnels:
        if not ContratPersonnel.objects.filter(personnel=personnel).exists():
            type_contrat = random.choice(types_contrat)
            salaire_base = random.choice([250000, 300000, 350000, 400000, 450000, 500000])
            
            ContratPersonnel.objects.create(
                personnel=personnel,
                type_contrat=type_contrat,
                date_debut=date.today() - timedelta(days=random.randint(365, 1095)),
                salaire_base=salaire_base,
                taux_horaire=salaire_base / 160,
                avantages=random.choice(['', 'Prime de transport', 'Ticket restaurant', 'Mutuelle']),
                actif=True
            )
            created_contrats += 1
    
    # Créer des feuilles de paie pour les 6 derniers mois
    for personnel in personnels:
        for i in range(6):
            mois = date.today().month - i
            annee = date.today().year
            if mois <= 0:
                mois += 12
                annee -= 1
            
            if not FeuillePaie.objects.filter(personnel=personnel, mois=mois, annee=annee).exists():
                contrat = ContratPersonnel.objects.filter(personnel=personnel).first()
                salaire_base = contrat.salaire_base if contrat else 300000
                
                heures_travaillees = random.randint(140, 180)
                heures_sup = random.randint(0, 20)
                prime_presence = random.randint(0, 50000)
                prime_performance = random.randint(0, 75000)
                avantages = random.randint(0, 30000)
                
                total_brut = salaire_base + (heures_sup * 2000) + prime_presence + prime_performance + avantages
                cotisations = total_brut * Decimal('0.15')
                total_net = total_brut - cotisations
                
                FeuillePaie.objects.create(
                    personnel=personnel,
                    mois=mois,
                    annee=annee,
                    salaire_base=salaire_base,
                    heures_travaillees=heures_travaillees,
                    heures_sup=heures_sup,
                    prime_presence=prime_presence,
                    prime_performance=prime_performance,
                    avantages=avantages,
                    total_brut=total_brut,
                    cotisations=cotisations,
                    total_net=total_net,
                    statut=random.choice(['paye', 'paye', 'valide']),
                    date_paiement=date(annee, mois, 28) if random.random() > 0.2 else None
                )
                created_paie += 1
    
    print(f"✅ {created_contrats} contrats créés")
    print(f"✅ {created_paie} feuilles de paie créées")
    print(f"Total contrats: {ContratPersonnel.objects.count()}")
    print(f"Total feuilles de paie: {FeuillePaie.objects.count()}")


def create_reactifs_mouvements():
    print("\n" + "="*50)
    print("CRÉATION DES MOUVEMENTS DE STOCK")
    print("="*50)
    
    reactifs = list(Reactif.objects.all())
    utilisateurs = list(User.objects.filter(role__in=['technicien', 'biologiste']))
    analyses = list(AnalyseRealisee.objects.all())
    
    if not reactifs or not utilisateurs:
        print("⚠️  Pas assez de données pour créer des mouvements")
        return
    
    created_count = 0
    
    for reactif in reactifs:
        # Créer des entrées de stock
        for _ in range(random.randint(1, 3)):
            MouvementStock.objects.create(
                reactif=reactif,
                type='entree',
                quantite=random.randint(10, 50),
                utilisateur=random.choice(utilisateurs),
                motif=f"Livraison {random.choice(['fournisseur', 'stock initial', 'commande'])}"
            )
            created_count += 1
        
        # Créer des sorties de stock liées à des analyses
        for _ in range(random.randint(2, 8)):
            analyse = random.choice(analyses) if analyses else None
            MouvementStock.objects.create(
                reactif=reactif,
                type='sortie',
                quantite=random.randint(1, 5),
                utilisateur=random.choice(utilisateurs),
                motif=f"Utilisation pour analyse",
                analyse_liee=analyse
            )
            created_count += 1
    
    print(f"✅ {created_count} mouvements de stock créés")
    print(f"Total mouvements: {MouvementStock.objects.count()}")


def create_controle_qualite():
    print("\n" + "="*50)
    print("CRÉATION DES CONTRÔLES QUALITÉ")
    print("="*50)
    
    analyses = list(Analyse.objects.filter(actif=True))
    techniciens = list(User.objects.filter(role='technicien'))
    
    if not analyses or not techniciens:
        print("⚠️  Pas assez de données pour créer des contrôles qualité")
        return
    
    types_controle = ['interne', 'externe', 'calibration']
    resultats = ['conforme', 'conforme', 'conforme', 'non_conforme']
    created_count = 0
    
    for analyse in analyses[:10]:  # Pour 10 analyses
        for _ in range(random.randint(1, 4)):
            date_controle = date.today() - timedelta(days=random.randint(0, 90))
            
            ControleQualite.objects.create(
                analyse=analyse,
                type_controle=random.choice(types_controle),
                date_controle=date_controle,
                technicien=random.choice(techniciens),
                valeur_cible=f"{random.uniform(10, 100):.2f}",
                valeur_obtenue=f"{random.uniform(9, 101):.2f}",
                resultat=random.choice(resultats),
                observations=random.choice(['', 'OK', 'À revoir', 'Étalonnage nécessaire']) if random.random() > 0.5 else ''
            )
            created_count += 1
    
    print(f"✅ {created_count} contrôles qualité créés")
    print(f"Total contrôles qualité: {ControleQualite.objects.count()}")


def create_indicateurs_performance():
    print("\n" + "="*50)
    print("CRÉATION DES INDICATEURS DE PERFORMANCE")
    print("="*50)
    
    personnels = list(User.objects.filter(role__in=['biologiste', 'technicien']))
    
    if not personnels:
        print("⚠️  Pas de personnel pour créer des indicateurs")
        return
    
    created_count = 0
    
    for i in range(6):  # 6 derniers mois
        mois = date.today().month - i
        annee = date.today().year
        if mois <= 0:
            mois += 12
            annee -= 1
        
        for personnel in personnels:
            if not IndicateurPerformance.objects.filter(personnel=personnel, mois=mois, annee=annee).exists():
                # Compter les analyses réalisées par ce personnel
                if personnel.role == 'technicien':
                    nb_analyses = AnalyseRealisee.objects.filter(
                        technicien=personnel,
                        date_debut__month=mois,
                        date_debut__year=annee
                    ).count()
                else:  # biologiste
                    nb_analyses = AnalyseRealisee.objects.filter(
                        biologiste_validateur=personnel,
                        date_validation__month=mois,
                        date_validation__year=annee
                    ).count()
                
                ca_genere = nb_analyses * random.randint(5000, 15000)
                
                IndicateurPerformance.objects.create(
                    personnel=personnel,
                    mois=mois,
                    annee=annee,
                    nb_analyses=nb_analyses,
                    nb_patients=random.randint(10, 50),
                    ca_genere=ca_genere,
                    taux_occupation=random.uniform(60, 95),
                    qualite_notes=random.randint(7, 10),
                    prime_performance=random.randint(25000, 100000) if nb_analyses > 20 else 0
                )
                created_count += 1
    
    print(f"✅ {created_count} indicateurs de performance créés")
    print(f"Total indicateurs: {IndicateurPerformance.objects.count()}")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("PEUPLEMENT COMPLET DE LA BASE DE DONNÉES - LABORATOIRE MÉDICAL")
    print("="*60)
    
    create_users()
    create_patients()
    create_medecins()
    create_rendezvous()
    create_prelevements()
    create_analyses_realisees()
    create_factures_paiements()
    create_presences()
    create_contrats_paie()
    create_reactifs_mouvements()
    create_controle_qualite()
    create_indicateurs_performance()
    
    print("\n" + "="*60)
    print("PEUPLEMENT TERMINÉ AVEC SUCCÈS !")
    print("="*60)
    print(f"\n📊 RÉCAPITULATIF FINAL:")
    print(f"👤 Patients: {Patient.objects.count()}")
    print(f"👨‍⚕️ Médecins prescripteurs: {MedecinPrescripteur.objects.count()}")
    print(f"👥 Utilisateurs totaux: {User.objects.count()}")
    print(f"📅 Rendez-vous: {RendezVous.objects.count()}")
    print(f"💉 Prélèvements: {Prelevement.objects.count()}")
    print(f"🔬 Analyses réalisées: {AnalyseRealisee.objects.count()}")
    print(f"📊 Résultats d'analyses: {ResultatAnalyse.objects.count()}")
    print(f"📄 Comptes rendus: {CompteRendu.objects.count()}")
    print(f"💰 Factures: {Facture.objects.count()}")
    print(f"💵 Paiements: {Paiement.objects.count()}")
    print(f"⏰ Présences: {Presence.objects.count()}")
    print(f"📝 Contrats: {ContratPersonnel.objects.count()}")
    print(f"📋 Feuilles de paie: {FeuillePaie.objects.count()}")
    print(f"📦 Mouvements de stock: {MouvementStock.objects.count()}")
    print(f"✅ Contrôles qualité: {ControleQualite.objects.count()}")
    print(f"📈 Indicateurs performance: {IndicateurPerformance.objects.count()}")
