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


def create_categories_analyses():
    print("\n" + "="*50)
    print("CRÉATION DES CATÉGORIES D'ANALYSES")
    print("="*50)
    
    categories = [
        "Biochimie", "Hématologie", "Immunologie", "Microbiologie", 
        "Parasitologie", "Sérologie", "Hormonologie", "Toxicologie"
    ]
    
    created_count = 0
    for cat in categories:
        categorie, created = CategorieAnalyse.objects.get_or_create(nom=cat)
        if created:
            created_count += 1
            print(f"✅ Catégorie: {cat}")
    
    print(f"Total catégories créées: {created_count}")
    print(f"Total catégories dans la base: {CategorieAnalyse.objects.count()}")


def create_analyses():
    print("\n" + "="*50)
    print("CRÉATION DES ANALYSES")
    print("="*50)
    
    categories = {cat.nom: cat for cat in CategorieAnalyse.objects.all()}
    
    analyses_data = [
        # Biochimie
        {"code": "GLY", "nom": "Glycémie", "categorie": "Biochimie", "type": "sang", "prix": 2500, "delai": 2},
        {"code": "CREAT", "nom": "Créatinine", "categorie": "Biochimie", "type": "sang", "prix": 3000, "delai": 2},
        {"code": "UREE", "nom": "Urée", "categorie": "Biochimie", "type": "sang", "prix": 2800, "delai": 2},
        {"code": "ALAT", "nom": "ALAT (TGP)", "categorie": "Biochimie", "type": "sang", "prix": 3500, "delai": 3},
        {"code": "ASAT", "nom": "ASAT (TGO)", "categorie": "Biochimie", "type": "sang", "prix": 3500, "delai": 3},
        {"code": "CHOL", "nom": "Cholestérol total", "categorie": "Biochimie", "type": "sang", "prix": 3500, "delai": 2},
        {"code": "HDL", "nom": "HDL-Cholestérol", "categorie": "Biochimie", "type": "sang", "prix": 4000, "delai": 2},
        {"code": "TG", "nom": "Triglycérides", "categorie": "Biochimie", "type": "sang", "prix": 3500, "delai": 2},
        
        # Hématologie
        {"code": "NFS", "nom": "Numération formule sanguine", "categorie": "Hématologie", "type": "sang", "prix": 5000, "delai": 3},
        {"code": "VS", "nom": "Vitesse de sédimentation", "categorie": "Hématologie", "type": "sang", "prix": 2500, "delai": 2},
        {"code": "TP", "nom": "Taux de prothrombine", "categorie": "Hématologie", "type": "sang", "prix": 4500, "delai": 3},
        {"code": "GR", "nom": "Groupage rhésus", "categorie": "Hématologie", "type": "sang", "prix": 3500, "delai": 1},
        
        # Immunologie
        {"code": "CRP", "nom": "Protéine C réactive", "categorie": "Immunologie", "type": "sang", "prix": 4000, "delai": 2},
        {"code": "ASLO", "nom": "Antistreptolysines O", "categorie": "Immunologie", "type": "sang", "prix": 4500, "delai": 3},
        {"code": "FR", "nom": "Facteur rhumatoïde", "categorie": "Immunologie", "type": "sang", "prix": 5000, "delai": 3},
        
        # Microbiologie
        {"code": "ECBU", "nom": "Examen cytobactériologique des urines", "categorie": "Microbiologie", "type": "urine", "prix": 4000, "delai": 3},
        {"code": "COP", "nom": "Coproculture", "categorie": "Microbiologie", "type": "selle", "prix": 5000, "delai": 3},
        
        # Parasitologie
        {"code": "GE", "nom": "Goutte épaisse", "categorie": "Parasitologie", "type": "sang", "prix": 3000, "delai": 1},
        {"code": "TPAL", "nom": "Test de paludisme", "categorie": "Parasitologie", "type": "sang", "prix": 3500, "delai": 1},
        {"code": "EPS", "nom": "Examen parasitologique des selles", "categorie": "Parasitologie", "type": "selle", "prix": 4000, "delai": 2},
        
        # Sérologie
        {"code": "WIDAL", "nom": "Widal", "categorie": "Sérologie", "type": "sang", "prix": 4500, "delai": 2},
        {"code": "HIV", "nom": "Sérologie VIH", "categorie": "Sérologie", "type": "sang", "prix": 6000, "delai": 2},
        {"code": "HBS", "nom": "Antigène HBs", "categorie": "Sérologie", "type": "sang", "prix": 5500, "delai": 2},
    ]
    
    created_count = 0
    for data in analyses_data:
        if data['categorie'] in categories:
            analyse, created = Analyse.objects.get_or_create(
                code_analyse=data["code"],
                defaults={
                    "nom": data["nom"],
                    "categorie": categories[data["categorie"]],
                    "type_prelevement": data["type"],
                    "prix": Decimal(str(data["prix"])),
                    "delai_resultat": data["delai"],
                    "description": f"Analyse {data['nom']} - Test de laboratoire standard",
                    "actif": True
                }
            )
            if created:
                created_count += 1
    
    print(f"✅ {created_count} nouvelles analyses créées")
    print(f"Total analyses: {Analyse.objects.count()}")


def create_fournisseurs_reactifs():
    print("\n" + "="*50)
    print("CRÉATION DES FOURNISSEURS ET RÉACTIFS")
    print("="*50)
    
    fournisseurs_data = [
        {"nom": "BIO-RAD", "tel": "33 859 20 00", "email": "contact@bio-rad.sn"},
        {"nom": "BECKMAN COULTER", "tel": "33 849 50 00", "email": "info@beckman.sn"},
        {"nom": "ROCHE DIAGNOSTICS", "tel": "33 868 30 00", "email": "senegal@roche.com"},
    ]
    
    # Créer fournisseurs
    for f in fournisseurs_data:
        Fournisseur.objects.get_or_create(
            nom=f["nom"],
            defaults={
                "telephone": f["tel"],
                "email": f["email"],
                "adresse": "Dakar, Sénégal"
            }
        )
    
    print(f"✅ Fournisseurs: {Fournisseur.objects.count()}")
    
    # Créer réactifs
    fournisseurs = list(Fournisseur.objects.all())
    reactifs_data = [
        {"code": "GLUC-001", "nom": "Réactif Glucose", "categorie": "chimie", "stock": 50},
        {"code": "CREAT-001", "nom": "Réactif Créatinine", "categorie": "chimie", "stock": 40},
        {"code": "NFS-001", "nom": "Diluant NFS", "categorie": "hematologie", "stock": 30},
    ]
    
    created_count = 0
    for r in reactifs_data:
        reactif, created = Reactif.objects.get_or_create(
            code_reactif=r["code"],
            defaults={
                "nom": r["nom"],
                "categorie": r["categorie"],
                "fournisseur": random.choice(fournisseurs) if fournisseurs else None,
                "lot": f"LOT{random.randint(1000,9999)}",
                "date_expiration": date.today() + timedelta(days=random.randint(180, 365)),
                "condition_conservation": "frigo",
                "stock_minimum": 10,
                "stock_actuel": r["stock"],
                "prix_unitaire": Decimal(str(random.randint(20000, 50000))),
            }
        )
        if created:
            created_count += 1
    
    print(f"✅ {created_count} réactifs créés")
    print(f"Total réactifs: {Reactif.objects.count()}")


def create_equipements():
    print("\n" + "="*50)
    print("CRÉATION DES ÉQUIPEMENTS")
    print("="*50)
    
    equipements_data = [
        {"nom": "Analyseur biochimique", "type": "analyseur", "marque": "Beckman"},
        {"nom": "Automate d'hématologie", "type": "analyseur", "marque": "Sysmex"},
        {"nom": "Centrifugeuse", "type": "centrifugeuse", "marque": "Eppendorf"},
        {"nom": "Réfrigérateur médical", "type": "frigo", "marque": "Liebherr"},
        {"nom": "Microscope", "type": "microscope", "marque": "Zeiss"},
    ]
    
    created_count = 0
    for e in equipements_data:
        equip, created = Equipement.objects.get_or_create(
            nom=e["nom"],
            defaults={
                "type": e["type"],
                "marque": e["marque"],
                "modele": "Standard",
                "numero_serie": f"SN{random.randint(10000,99999)}",
                "date_acquisition": date.today() - timedelta(days=random.randint(365, 1095)),
                "statut": "operationnel",
                "prochaine_maintenance": date.today() + timedelta(days=random.randint(30, 90))
            }
        )
        if created:
            created_count += 1
    
    print(f"✅ {created_count} équipements créés")
    print(f"Total équipements: {Equipement.objects.count()}")


def create_contrats_paie():
    print("\n" + "="*50)
    print("CRÉATION DES CONTRATS ET FEUILLES DE PAIE")
    print("="*50)
    
    personnels = list(User.objects.filter(role__in=['biologiste', 'technicien', 'secretaire']))
    
    # Contrats
    created_contrats = 0
    for personnel in personnels:
        if not ContratPersonnel.objects.filter(personnel=personnel).exists():
            ContratPersonnel.objects.create(
                personnel=personnel,
                type_contrat=random.choice(['CDI', 'CDI', 'CDD']),
                date_debut=date.today() - timedelta(days=random.randint(365, 1095)),
                salaire_base=random.choice([250000, 300000, 350000, 400000]),
                taux_horaire=2000,
                avantages=random.choice(['Prime de transport', 'Mutuelle', 'Ticket restaurant']),
                actif=True
            )
            created_contrats += 1
    
    print(f"✅ {created_contrats} contrats créés")
    print(f"Total contrats: {ContratPersonnel.objects.count()}")


def create_rendezvous():
    print("\n" + "="*50)
    print("CRÉATION DES RENDEZ-VOUS")
    print("="*50)
    
    patients = list(Patient.objects.all())
    analyses = list(Analyse.objects.filter(actif=True))
    
    if not patients or not analyses:
        print("⚠️  Pas assez de données pour créer des rendez-vous")
        return
    
    created_count = 0
    for i in range(30):
        jour = date.today() + timedelta(days=random.randint(-5, 15))
        heure = random.randint(8, 16)
        minute = random.choice([0, 30])
        
        rdv, created = RendezVous.objects.get_or_create(
            patient=random.choice(patients),
            date=jour,
            heure_debut=time(heure, minute),
            defaults={
                'heure_fin': time(heure + 1, minute),
                'statut': random.choice(['programme', 'confirme']),
            }
        )
        if created:
            rdv.analyses.set(random.sample(analyses, k=random.randint(1, 3)))
            created_count += 1
    
    print(f"✅ {created_count} rendez-vous créés")
    print(f"Total rendez-vous: {RendezVous.objects.count()}")


def create_presences():
    print("\n" + "="*50)
    print("CRÉATION DES PRÉSENCES DU PERSONNEL")
    print("="*50)
    
    # Supprimer toutes les présences existantes
    try:
        ancien_count = Presence.objects.count()
        if ancien_count > 0:
            Presence.objects.all().delete()
            print(f"🗑️  {ancien_count} anciennes présences supprimées")
    except Exception as e:
        print(f"⚠️  Impossible de supprimer les présences: {e}")
    
    personnels = list(User.objects.filter(role__in=['biologiste', 'technicien', 'secretaire']))
    
    if not personnels:
        print("⚠️  Pas de personnel pour créer des présences")
        return
    
    created_count = 0
    
    for i in range(30):  # 30 derniers jours
        jour = date.today() - timedelta(days=i)
        for personnel in personnels:
            try:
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
            except Exception as e:
                print(f"⚠️  Erreur pour {personnel} le {jour}: {e}")
                continue
    
    print(f"✅ {created_count} nouvelles présences créées")
    print(f"Total présences: {Presence.objects.count()}")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("PEUPLEMENT COMPLET DE LA BASE DE DONNÉES")
    print("="*60)
    
    create_users()
    create_patients()
    create_medecins()
    create_categories_analyses()
    create_analyses()
    create_fournisseurs_reactifs()
    create_equipements()
    create_contrats_paie()
    create_rendezvous()
    create_presences()
    
    print("\n" + "="*60)
    print("✅ PEUPLEMENT TERMINÉ AVEC SUCCÈS !")
    print("="*60)
    print(f"\n📊 RÉCAPITULATIF FINAL:")
    print(f"👤 Patients: {Patient.objects.count()}")
    print(f"👨‍⚕️ Médecins: {MedecinPrescripteur.objects.count()}")
    print(f"👥 Utilisateurs: {User.objects.count()}")
    print(f"📅 Rendez-vous: {RendezVous.objects.count()}")
    print(f"🔬 Analyses: {Analyse.objects.count()}")
    print(f"📦 Réactifs: {Reactif.objects.count()}")
    print(f"🔧 Équipements: {Equipement.objects.count()}")
    print(f"⏰ Présences: {Presence.objects.count()}")
    print(f"📝 Contrats: {ContratPersonnel.objects.count()}")
