#!/usr/bin/env python
import os
import django
import random
from datetime import date, timedelta, datetime
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'laboratoire_medical.settings')
django.setup()

from core.models import (
    User, Patient, MedecinPrescripteur, CategorieAnalyse, 
    Analyse, ParametreAnalyse, Fournisseur, Reactif, Equipement
)

def create_categories():
    print("Création des catégories d'analyses...")
    categories = [
        "Biochimie", "Hématologie", "Immunologie", "Microbiologie", 
        "Parasitologie", "Sérologie", "Hormonologie", "Toxicologie"
    ]
    for cat in categories:
        CategorieAnalyse.objects.get_or_create(nom=cat)
    print(f"{CategorieAnalyse.objects.count()} catégories créées")

def create_analyses():
    print("\nCréation des analyses...")
    categories = list(CategorieAnalyse.objects.all())
    
    analyses_data = [
        # Biochimie
        {"code": "GLY", "nom": "Glycémie", "categorie": "Biochimie", "type": "sang", "prix": 2500, "delai": 2},
        {"code": "CREAT", "nom": "Créatinine", "categorie": "Biochimie", "type": "sang", "prix": 3000, "delai": 2},
        {"code": "UREE", "nom": "Urée", "categorie": "Biochimie", "type": "sang", "prix": 2800, "delai": 2},
        {"code": "TP", "nom": "Protéines totales", "categorie": "Biochimie", "type": "sang", "prix": 3200, "delai": 3},
        {"code": "ALAT", "nom": "ALAT (TGP)", "categorie": "Biochimie", "type": "sang", "prix": 3500, "delai": 3},
        {"code": "ASAT", "nom": "ASAT (TGO)", "categorie": "Biochimie", "type": "sang", "prix": 3500, "delai": 3},
        {"code": "PAL", "nom": "Phosphatases alcalines", "categorie": "Biochimie", "type": "sang", "prix": 3800, "delai": 3},
        {"code": "GGT", "nom": "Gamma-GT", "categorie": "Biochimie", "type": "sang", "prix": 3800, "delai": 3},
        {"code": "BILT", "nom": "Bilirubine totale", "categorie": "Biochimie", "type": "sang", "prix": 3000, "delai": 2},
        {"code": "BILD", "nom": "Bilirubine directe", "categorie": "Biochimie", "type": "sang", "prix": 3000, "delai": 2},
        {"code": "CHOL", "nom": "Cholestérol total", "categorie": "Biochimie", "type": "sang", "prix": 3500, "delai": 2},
        {"code": "HDL", "nom": "HDL-Cholestérol", "categorie": "Biochimie", "type": "sang", "prix": 4000, "delai": 2},
        {"code": "LDL", "nom": "LDL-Cholestérol", "categorie": "Biochimie", "type": "sang", "prix": 4000, "delai": 2},
        {"code": "TG", "nom": "Triglycérides", "categorie": "Biochimie", "type": "sang", "prix": 3500, "delai": 2},
        {"code": "ACUR", "nom": "Acide urique", "categorie": "Biochimie", "type": "sang", "prix": 3000, "delai": 2},
        
        # Hématologie
        {"code": "NFS", "nom": "Numération formule sanguine", "categorie": "Hématologie", "type": "sang", "prix": 5000, "delai": 3},
        {"code": "VS", "nom": "Vitesse de sédimentation", "categorie": "Hématologie", "type": "sang", "prix": 2500, "delai": 2},
        {"code": "TP", "nom": "Taux de prothrombine", "categorie": "Hématologie", "type": "sang", "prix": 4500, "delai": 3},
        {"code": "TCA", "nom": "Temps de céphaline activée", "categorie": "Hématologie", "type": "sang", "prix": 4500, "delai": 3},
        {"code": "GR", "nom": "Groupage rhésus", "categorie": "Hématologie", "type": "sang", "prix": 3500, "delai": 1},
        {"code": "FER", "nom": "Fer sérique", "categorie": "Hématologie", "type": "sang", "prix": 4000, "delai": 2},
        {"code": "FERR", "nom": "Ferritine", "categorie": "Hématologie", "type": "sang", "prix": 5500, "delai": 3},
        
        # Immunologie
        {"code": "CRP", "nom": "Protéine C réactive", "categorie": "Immunologie", "type": "sang", "prix": 4000, "delai": 2},
        {"code": "ASLO", "nom": "Antistreptolysines O", "categorie": "Immunologie", "type": "sang", "prix": 4500, "delai": 3},
        {"code": "FR", "nom": "Facteur rhumatoïde", "categorie": "Immunologie", "type": "sang", "prix": 5000, "delai": 3},
        {"code": "ACAN", "nom": "Anticorps antinucléaires", "categorie": "Immunologie", "type": "sang", "prix": 8000, "delai": 4},
        
        # Microbiologie
        {"code": "ECBU", "nom": "Examen cytobactériologique des urines", "categorie": "Microbiologie", "type": "urine", "prix": 4000, "delai": 3},
        {"code": "COP", "nom": "Coproculture", "categorie": "Microbiologie", "type": "selle", "prix": 5000, "delai": 3},
        {"code": "HEM", "nom": "Hémoculture", "categorie": "Microbiologie", "type": "sang", "prix": 8000, "delai": 5},
        {"code": "PRC", "nom": "Prélèvement de gorge", "categorie": "Microbiologie", "type": "salive", "prix": 3500, "delai": 2},
        
        # Parasitologie
        {"code": "GE", "nom": "Goutte épaisse", "categorie": "Parasitologie", "type": "sang", "prix": 3000, "delai": 1},
        {"code": "TPAL", "nom": "Test de paludisme", "categorie": "Parasitologie", "type": "sang", "prix": 3500, "delai": 1},
        {"code": "EPS", "nom": "Examen parasitologique des selles", "categorie": "Parasitologie", "type": "selle", "prix": 4000, "delai": 2},
        {"code": "SE", "nom": "Selles - recherche d'œufs", "categorie": "Parasitologie", "type": "selle", "prix": 3500, "delai": 2},
        
        # Sérologie
        {"code": "WIDAL", "nom": "Widal", "categorie": "Sérologie", "type": "sang", "prix": 4500, "delai": 2},
        {"code": "TPHA", "nom": "TPHA - Syphilis", "categorie": "Sérologie", "type": "sang", "prix": 5000, "delai": 2},
        {"code": "VDRL", "nom": "VDRL - Syphilis", "categorie": "Sérologie", "type": "sang", "prix": 4000, "delai": 2},
        {"code": "HIV", "nom": "Sérologie VIH", "categorie": "Sérologie", "type": "sang", "prix": 6000, "delai": 2},
        {"code": "HBS", "nom": "Antigène HBs", "categorie": "Sérologie", "type": "sang", "prix": 5500, "delai": 2},
        {"code": "HCV", "nom": "Anticorps anti-VHC", "categorie": "Sérologie", "type": "sang", "prix": 6000, "delai": 2},
    ]
    
    created = 0
    for data in analyses_data:
        categorie = CategorieAnalyse.objects.get(nom=data["categorie"])
        analyse, created_flag = Analyse.objects.get_or_create(
            code_analyse=data["code"],
            defaults={
                "nom": data["nom"],
                "categorie": categorie,
                "type_prelevement": data["type"],
                "prix": Decimal(str(data["prix"])),
                "delai_resultat": data["delai"],
                "description": f"Analyse {data['nom']} - Test de laboratoire standard",
                "actif": True
            }
        )
        if created_flag:
            created += 1
    print(f"{created} nouvelles analyses créées, total: {Analyse.objects.count()}")

def create_parametres():
    print("\nCréation des paramètres d'analyses...")
    parametres_data = [
        # Glycémie
        {"analyse": "GLY", "nom": "Glucose", "unite": "g/L", "min": 0.7, "max": 1.1},
        # Créatinine
        {"analyse": "CREAT", "nom": "Créatinine", "unite": "mg/L", "min": 6, "max": 12},
        # Urée
        {"analyse": "UREE", "nom": "Urée", "unite": "g/L", "min": 0.15, "max": 0.45},
        # NFS - plusieurs paramètres
        {"analyse": "NFS", "nom": "Globules rouges", "unite": "M/µL", "min": 4.5, "max": 5.5},
        {"analyse": "NFS", "nom": "Hémoglobine", "unite": "g/dL", "min": 13, "max": 17},
        {"analyse": "NFS", "nom": "Hématocrite", "unite": "%", "min": 40, "max": 52},
        {"analyse": "NFS", "nom": "Globules blancs", "unite": "/µL", "min": 4000, "max": 10000},
        {"analyse": "NFS", "nom": "Plaquettes", "unite": "/µL", "min": 150000, "max": 450000},
    ]
    
    created = 0
    for data in parametres_data:
        try:
            analyse = Analyse.objects.get(code_analyse=data["analyse"])
            param, created_flag = ParametreAnalyse.objects.get_or_create(
                analyse=analyse,
                nom=data["nom"],
                defaults={
                    "unite": data["unite"],
                    "valeur_min": data["min"],
                    "valeur_max": data["max"],
                    "ordre": 0
                }
            )
            if created_flag:
                created += 1
        except Analyse.DoesNotExist:
            pass
    print(f"{created} paramètres créés")

def create_medecins():
    print("\nCréation des médecins prescripteurs...")
    medecins = [
        {"nom": "Diop", "prenom": "Mamadou", "specialite": "Généraliste", "hopital": "Hôpital Principal"},
        {"nom": "Fall", "prenom": "Aminata", "specialite": "Pédiatre", "hopital": "Hôpital pour Enfants"},
        {"nom": "Ndiaye", "prenom": "Oumar", "specialite": "Cardiologue", "hopital": "Clinique de la Madeleine"},
        {"nom": "Sow", "prenom": "Fatou", "specialite": "Gynécologue", "hopital": "Centre de Santé G"},
        {"nom": "Ba", "prenom": "Ibrahima", "specialite": "Interniste", "hopital": "Hôpital Général"},
    ]
    
    created = 0
    for m in medecins:
        med, created_flag = MedecinPrescripteur.objects.get_or_create(
            nom=m["nom"],
            prenom=m["prenom"],
            defaults={
                "specialite": m["specialite"],
                "numero_ordre": f"ORD{random.randint(1000,9999)}",
                "telephone": f"77{random.randint(100,999)}{random.randint(10,99)}{random.randint(10,99)}",
                "hopital": m["hopital"],
                "actif": True
            }
        )
        if created_flag:
            created += 1
    print(f"{created} médecins créés")

def create_fournisseurs():
    print("\nCréation des fournisseurs...")
    fournisseurs = [
        {"nom": "BIO-RAD", "telephone": "33 859 20 00", "email": "contact@bio-rad.sn"},
        {"nom": "BECKMAN COULTER", "telephone": "33 849 50 00", "email": "info@beckman.sn"},
        {"nom": "ROCHE DIAGNOSTICS", "telephone": "33 868 30 00", "email": "senegal@roche.com"},
        {"nom": "SIEMENS HEALTHINEERS", "telephone": "33 849 60 00", "email": "contact@siemens.sn"},
        {"nom": "ABBOTT", "telephone": "33 869 70 00", "email": "senegal@abbott.com"},
    ]
    
    created = 0
    for f in fournisseurs:
        four, created_flag = Fournisseur.objects.get_or_create(
            nom=f["nom"],
            defaults={
                "telephone": f["telephone"],
                "email": f["email"],
                "adresse": "Dakar, Sénégal"
            }
        )
        if created_flag:
            created += 1
    print(f"{created} fournisseurs créés")

def create_reactifs():
    print("\nCréation des réactifs...")
    fournisseurs = list(Fournisseur.objects.all())
    reactifs_data = [
        {"code": "GLUC-001", "nom": "Réactif Glucose", "categorie": "chimie", "lot": f"LOT{random.randint(1000,9999)}", "stock": 50, "min": 10, "prix": 25000},
        {"code": "CREAT-001", "nom": "Réactif Créatinine", "categorie": "chimie", "lot": f"LOT{random.randint(1000,9999)}", "stock": 40, "min": 10, "prix": 30000},
        {"code": "NFS-001", "nom": "Diluant NFS", "categorie": "hematologie", "lot": f"LOT{random.randint(1000,9999)}", "stock": 30, "min": 8, "prix": 45000},
        {"code": "NFS-002", "nom": "Lysant NFS", "categorie": "hematologie", "lot": f"LOT{random.randint(1000,9999)}", "stock": 25, "min": 8, "prix": 40000},
        {"code": "CRP-001", "nom": "Réactif CRP", "categorie": "immunologie", "lot": f"LOT{random.randint(1000,9999)}", "stock": 20, "min": 5, "prix": 55000},
    ]
    
    created = 0
    for r in reactifs_data:
        fournisseur = random.choice(fournisseurs) if fournisseurs else None
        reactif, created_flag = Reactif.objects.get_or_create(
            code_reactif=r["code"],
            defaults={
                "nom": r["nom"],
                "categorie": r["categorie"],
                "fournisseur": fournisseur,
                "lot": r["lot"],
                "date_expiration": date.today() + timedelta(days=random.randint(180, 365)),
                "condition_conservation": random.choice(['frigo', 'ambiant']),
                "stock_minimum": r["min"],
                "stock_actuel": r["stock"],
                "prix_unitaire": Decimal(str(r["prix"])),
                "emplacement": f"Etagère {random.choice(['A','B','C'])}{random.randint(1,5)}"
            }
        )
        if created_flag:
            created += 1
    print(f"{created} réactifs créés")

def create_equipements():
    print("\nCréation des équipements...")
    equipements = [
        {"nom": "Analyseur biochimique", "type": "analyseur", "marque": "Beckman", "modele": "AU680"},
        {"nom": "Automate d'hématologie", "type": "analyseur", "marque": "Sysmex", "modele": "XN-1000"},
        {"nom": "Centrifugeuse", "type": "centrifugeuse", "marque": "Eppendorf", "modele": "5810R"},
        {"nom": "Réfrigérateur médical", "type": "frigo", "marque": "Liebherr", "modele": "MedLine"},
        {"nom": "Incubateur", "type": "incubateur", "marque": "Memmert", "modele": "IN110"},
        {"nom": "Microscope", "type": "microscope", "marque": "Zeiss", "modele": "Primo Star"},
    ]
    
    created = 0
    for e in equipements:
        equip, created_flag = Equipement.objects.get_or_create(
            nom=e["nom"],
            defaults={
                "type": e["type"],
                "marque": e["marque"],
                "modele": e["modele"],
                "numero_serie": f"SN{random.randint(10000,99999)}",
                "date_acquisition": date.today() - timedelta(days=random.randint(365, 1095)),
                "statut": 'operationnel',
                "prochaine_maintenance": date.today() + timedelta(days=random.randint(30, 90))
            }
        )
        if created_flag:
            created += 1
    print(f"{created} équipements créés")

if __name__ == "__main__":
    print("=" * 50)
    print("PEUPLEMENT DE LA BASE DE DONNÉES - LABORATOIRE")
    print("=" * 50)
    
    create_categories()
    create_analyses()
    create_parametres()
    create_medecins()
    create_fournisseurs()
    create_reactifs()
    create_equipements()
    
    print("\n" + "=" * 50)
    print("PEUPLEMENT TERMINÉ AVEC SUCCÈS !")
    print("=" * 50)
    print(f"Catégories: {CategorieAnalyse.objects.count()}")
    print(f"Analyses: {Analyse.objects.count()}")
    print(f"Paramètres: {ParametreAnalyse.objects.count()}")
    print(f"Médecins: {MedecinPrescripteur.objects.count()}")
    print(f"Fournisseurs: {Fournisseur.objects.count()}")
    print(f"Réactifs: {Reactif.objects.count()}")
    print(f"Équipements: {Equipement.objects.count()}")
