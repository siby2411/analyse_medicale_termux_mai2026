from django.db import models
from django.contrib.auth.models import AbstractUser
import datetime

class User(AbstractUser):
    EST_BIOLOGISTE = 'biologiste'
    EST_TECHNICIEN = 'technicien'
    EST_SECRETAIRE = 'secretaire'
    EST_ADMIN = 'admin'
    EST_PATIENT = 'patient'
    EST_MEDECIN = 'medecin'
    
    ROLE_CHOICES = [
        (EST_BIOLOGISTE, 'Biologiste'),
        (EST_TECHNICIEN, 'Technicien de laboratoire'),
        (EST_SECRETAIRE, 'Secrétaire'),
        (EST_ADMIN, 'Administrateur'),
        (EST_PATIENT, 'Patient'),
        (EST_MEDECIN, 'Médecin prescripteur'),
    ]
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=EST_PATIENT)
    phone = models.CharField(max_length=20, blank=True)
    adresse = models.TextField(blank=True)
    matricule = models.CharField(max_length=20, unique=True, blank=True, null=True)
    photo = models.ImageField(upload_to='photos/', blank=True)

    def save(self, *args, **kwargs):
        if not self.matricule and self.role in [self.EST_BIOLOGISTE, self.EST_TECHNICIEN]:
            prefix = 'BIO' if self.role == self.EST_BIOLOGISTE else 'TECH'
            last = User.objects.filter(role=self.role).order_by('id').last()
            if last and last.matricule:
                last_num = int(last.matricule.split('-')[-1])
                new_num = last_num + 1
            else:
                new_num = 1
            self.matricule = f"{prefix}-{datetime.datetime.now().year}-{new_num:04d}"
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'


class Patient(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='patient_profile')
    code_patient = models.CharField(max_length=20, unique=True, editable=False)
    date_naissance = models.DateField()
    lieu_naissance = models.CharField(max_length=100, blank=True)
    sexe = models.CharField(max_length=10, choices=[('M', 'Masculin'), ('F', 'Féminin')])
    groupe_sanguin = models.CharField(max_length=5, blank=True, choices=[
        ('A+', 'A+'), ('A-', 'A-'), ('B+', 'B+'), ('B-', 'B-'),
        ('O+', 'O+'), ('O-', 'O-'), ('AB+', 'AB+'), ('AB-', 'AB-')
    ])
    allergies = models.TextField(blank=True)
    antecedent_medicaux = models.TextField(blank=True)
    medecin_traitant = models.CharField(max_length=100, blank=True)
    assurance = models.CharField(max_length=100, blank=True)
    numero_secu = models.CharField(max_length=50, blank=True)
    profession = models.CharField(max_length=100, blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.code_patient:
            last = Patient.objects.all().order_by('id').last()
            if last:
                last_num = int(last.code_patient.split('-')[-1])
                new_num = last_num + 1
            else:
                new_num = 1
            self.code_patient = f"PAT-{datetime.datetime.now().year}-{new_num:04d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.code_patient}"


class MedecinPrescripteur(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='medecin_profile', null=True, blank=True)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    specialite = models.CharField(max_length=100)
    numero_ordre = models.CharField(max_length=50)
    telephone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    hopital = models.CharField(max_length=200)
    adresse = models.TextField(blank=True)
    actif = models.BooleanField(default=True)
    
    def __str__(self):
        return f"Dr. {self.nom} {self.prenom} - {self.specialite}"


class CategorieAnalyse(models.Model):
    nom = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return self.nom
    
    class Meta:
        verbose_name = "Catégorie d'analyse"
        verbose_name_plural = "Catégories d'analyses"


class Analyse(models.Model):
    TYPE_PRELEVEMENT = [
        ('sang', 'Sang'),
        ('urine', 'Urine'),
        ('selle', 'Selle'),
        ('salive', 'Salive'),
        ('liquide_cephalique', 'Liquide céphalo-rachidien'),
        ('biopsie', 'Biopsie'),
        ('autre', 'Autre'),
    ]
    
    STATUT_ANALYSE = [
        ('disponible', 'Disponible'),
        ('indisponible', 'Indisponible'),
        ('externe', 'Sous-traité'),
    ]
    
    code_analyse = models.CharField(max_length=20, unique=True)
    nom = models.CharField(max_length=200)
    categorie = models.ForeignKey(CategorieAnalyse, on_delete=models.CASCADE, related_name='analyses')
    type_prelevement = models.CharField(max_length=30, choices=TYPE_PRELEVEMENT)
    description = models.TextField(blank=True)
    prix = models.DecimalField(max_digits=10, decimal_places=2)
    delai_resultat = models.IntegerField(help_text="Délai en heures")
    materiel_necessaire = models.TextField(blank=True)
    conditions_specifiques = models.TextField(blank=True)
    statut = models.CharField(max_length=20, choices=STATUT_ANALYSE, default='disponible')
    actif = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.code_analyse} - {self.nom}"


class ParametreAnalyse(models.Model):
    analyse = models.ForeignKey(Analyse, on_delete=models.CASCADE, related_name='parametres')
    nom = models.CharField(max_length=100)
    unite = models.CharField(max_length=20, blank=True)
    valeur_min = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    valeur_max = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    valeur_normale = models.CharField(max_length=100, blank=True)
    ordre = models.IntegerField(default=0)
    
    def __str__(self):
        return f"{self.analyse.nom} - {self.nom}"


class Prelevement(models.Model):
    STATUT_PRELEVEMENT = [
        ('programme', 'Programmé'),
        ('effectue', 'Effectué'),
        ('refuse', 'Refusé'),
        ('reporte', 'Reporté'),
    ]
    
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='prelevements')
    analyses = models.ManyToManyField(Analyse, related_name='prelevements')
    medecin_prescripteur = models.ForeignKey(MedecinPrescripteur, on_delete=models.SET_NULL, null=True, blank=True)
    date_prelevement = models.DateTimeField()
    technicien = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, limit_choices_to={'role': 'technicien'})
    lieu_prelevement = models.CharField(max_length=200, default='Laboratoire')
    statut = models.CharField(max_length=20, choices=STATUT_PRELEVEMENT, default='programme')
    observations = models.TextField(blank=True)
    code_barre = models.CharField(max_length=100, blank=True, unique=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Prélèvement {self.id} - {self.patient.user.get_full_name()} - {self.date_prelevement.strftime('%d/%m/%Y')}"


class AnalyseRealisee(models.Model):
    STATUT_REALISATION = [
        ('en_attente', 'En attente'),
        ('en_cours', 'En cours'),
        ('valide', 'Validé'),
        ('rejete', 'Rejeté'),
    ]
    
    prelevement = models.ForeignKey(Prelevement, on_delete=models.CASCADE, related_name='analyses_realisees')
    analyse = models.ForeignKey(Analyse, on_delete=models.CASCADE)
    technicien = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='analyses_technicien')
    biologiste_validateur = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='analyses_validees')
    date_debut = models.DateTimeField(null=True, blank=True)
    date_fin = models.DateTimeField(null=True, blank=True)
    statut = models.CharField(max_length=20, choices=STATUT_REALISATION, default='en_attente')
    notes = models.TextField(blank=True)
    date_validation = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.prelevement} - {self.analyse.nom}"


class ResultatAnalyse(models.Model):
    analyse_realisee = models.ForeignKey(AnalyseRealisee, on_delete=models.CASCADE, related_name='resultats')
    parametre = models.ForeignKey(ParametreAnalyse, on_delete=models.CASCADE)
    valeur = models.CharField(max_length=100)
    interpretation = models.CharField(max_length=20, choices=[
        ('normal', 'Normal'),
        ('anormal', 'Anormal'),
        ('critique', 'Critique'),
    ], blank=True)
    commentaire = models.TextField(blank=True)
    date_saisie = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.parametre.nom}: {self.valeur} {self.parametre.unite}"


class CompteRendu(models.Model):
    analyse_realisee = models.OneToOneField(AnalyseRealisee, on_delete=models.CASCADE, related_name='compte_rendu')
    biologiste = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, limit_choices_to={'role': 'biologiste'})
    date_redaction = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    
    conclusion = models.TextField()
    recommandations = models.TextField(blank=True)
    observations = models.TextField(blank=True)
    
    document_pdf = models.FileField(upload_to='comptes_rendus/', blank=True)
    signe = models.BooleanField(default=False)
    date_signature = models.DateTimeField(null=True, blank=True)
    signature_electronique = models.CharField(max_length=255, blank=True)
    
    def __str__(self):
        return f"CR {self.analyse_realisee} - {self.date_redaction.date()}"


class Facture(models.Model):
    numero_facture = models.CharField(max_length=20, unique=True, editable=False)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='factures')
    prelevement = models.ForeignKey(Prelevement, on_delete=models.SET_NULL, null=True, blank=True, related_name='factures')
    date_emission = models.DateField(auto_now_add=True)
    date_echeance = models.DateField(null=True, blank=True)
    
    total_ht = models.DecimalField(max_digits=12, decimal_places=2)
    tva = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    remise = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_ttc = models.DecimalField(max_digits=12, decimal_places=2)
    
    montant_assurance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    montant_patient = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    prise_en_charge_assurance = models.BooleanField(default=False)
    assurance = models.CharField(max_length=100, blank=True)
    numero_bon_prise_en_charge = models.CharField(max_length=50, blank=True)
    
    reglee = models.BooleanField(default=False)
    date_reglement = models.DateField(null=True, blank=True)
    
    notes = models.TextField(blank=True)

    def save(self, *args, **kwargs):
        if not self.numero_facture:
            last = Facture.objects.all().order_by('id').last()
            if last:
                last_num = int(last.numero_facture.split('-')[-1])
                new_num = last_num + 1
            else:
                new_num = 1
            self.numero_facture = f"FACT-{datetime.datetime.now().year}-{new_num:04d}"
        
        self.total_ttc = self.total_ht + self.tva - self.remise
        self.montant_patient = self.total_ttc - self.montant_assurance
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.numero_facture} - {self.patient}"


class Paiement(models.Model):
    MODE_CHOICES = [
        ('especes', 'Espèces'),
        ('carte', 'Carte bancaire'),
        ('cheque', 'Chèque'),
        ('virement', 'Virement'),
        ('assurance', 'Prise en charge assurance'),
        ('mobile_money', 'Mobile Money (Orange Money, Wave)'),
    ]
    
    facture = models.ForeignKey(Facture, on_delete=models.CASCADE, related_name='paiements')
    montant = models.DecimalField(max_digits=12, decimal_places=2)
    mode = models.CharField(max_length=20, choices=MODE_CHOICES)
    date_paiement = models.DateField(auto_now_add=True)
    reference = models.CharField(max_length=100, blank=True)
    commentaire = models.TextField(blank=True)
    encaisse_par = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        total_paye = self.facture.paiements.aggregate(total=models.Sum('montant'))['total'] or 0
        if total_paye >= self.facture.total_ttc:
            self.facture.reglee = True
            self.facture.date_reglement = self.date_paiement
            self.facture.save()


class Fournisseur(models.Model):
    nom = models.CharField(max_length=200)
    adresse = models.TextField(blank=True)
    telephone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    contact = models.CharField(max_length=100, blank=True)
    nina = models.CharField(max_length=50, blank=True, help_text="Numéro d'identification nationale")
    rc = models.CharField(max_length=50, blank=True, help_text="Registre de commerce")
    
    def __str__(self):
        return self.nom


class Reactif(models.Model):
    CATEGORIE = [
        ('chimie', 'Chimie'),
        ('hematologie', 'Hématologie'),
        ('immunologie', 'Immunologie'),
        ('microbiologie', 'Microbiologie'),
        ('parasitologie', 'Parasitologie'),
        ('autre', 'Autre'),
    ]
    
    STATUT_CONSERVATION = [
        ('ambiant', 'Température ambiante'),
        ('frigo', 'Réfrigérateur (2-8°C)'),
        ('congelateur', 'Congélateur (-20°C)'),
        ('ultra_congelateur', 'Ultra-congélateur (-80°C)'),
    ]
    
    code_reactif = models.CharField(max_length=50, unique=True)
    nom = models.CharField(max_length=200)
    categorie = models.CharField(max_length=20, choices=CATEGORIE)
    fournisseur = models.ForeignKey(Fournisseur, on_delete=models.SET_NULL, null=True)
    lot = models.CharField(max_length=50)
    date_expiration = models.DateField()
    condition_conservation = models.CharField(max_length=30, choices=STATUT_CONSERVATION)
    stock_minimum = models.IntegerField(default=5)
    stock_actuel = models.IntegerField(default=0)
    prix_unitaire = models.DecimalField(max_digits=10, decimal_places=2)
    emplacement = models.CharField(max_length=100, blank=True)
    
    def __str__(self):
        return f"{self.code_reactif} - {self.nom} (Lot: {self.lot})"


class MouvementStock(models.Model):
    TYPE_MOUVEMENT = [
        ('entree', 'Entrée'),
        ('sortie', 'Sortie'),
        ('peremption', 'Péremption'),
        ('ajustement', 'Ajustement'),
    ]
    
    reactif = models.ForeignKey(Reactif, on_delete=models.CASCADE, related_name='mouvements')
    type = models.CharField(max_length=20, choices=TYPE_MOUVEMENT)
    quantite = models.IntegerField()
    date = models.DateTimeField(auto_now_add=True)
    utilisateur = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    motif = models.CharField(max_length=255)
    analyse_liee = models.ForeignKey(AnalyseRealisee, on_delete=models.SET_NULL, null=True, blank=True)
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.type == 'entree':
            self.reactif.stock_actuel += self.quantite
        else:
            self.reactif.stock_actuel -= self.quantite
        self.reactif.save()


class Equipement(models.Model):
    TYPE_EQUIPEMENT = [
        ('analyseur', 'Analyseur'),
        ('centrifugeuse', 'Centrifugeuse'),
        ('microscope', 'Microscope'),
        ('incubateur', 'Incubateur'),
        ('frigo', 'Réfrigérateur'),
        ('autre', 'Autre'),
    ]
    
    STATUT_EQUIPEMENT = [
        ('operationnel', 'Opérationnel'),
        ('maintenance', 'En maintenance'),
        ('panne', 'En panne'),
        ('hors_service', 'Hors service'),
    ]
    
    nom = models.CharField(max_length=100)
    type = models.CharField(max_length=20, choices=TYPE_EQUIPEMENT)
    marque = models.CharField(max_length=100)
    modele = models.CharField(max_length=100)
    numero_serie = models.CharField(max_length=50, unique=True)
    date_acquisition = models.DateField()
    date_derniere_maintenance = models.DateField(null=True, blank=True)
    prochaine_maintenance = models.DateField(null=True, blank=True)
    statut = models.CharField(max_length=20, choices=STATUT_EQUIPEMENT, default='operationnel')
    notes = models.TextField(blank=True)
    
    def __str__(self):
        return f"{self.nom} - {self.marque} {self.modele}"


class ControleQualite(models.Model):
    TYPE_CONTROLE = [
        ('interne', 'Contrôle interne'),
        ('externe', 'Contrôle externe'),
        ('calibration', 'Calibration'),
    ]
    
    RESULTAT = [
        ('conforme', 'Conforme'),
        ('non_conforme', 'Non conforme'),
        ('a_revoir', 'À revoir'),
    ]
    
    analyse = models.ForeignKey(Analyse, on_delete=models.CASCADE, related_name='controles_qualite')
    type_controle = models.CharField(max_length=20, choices=TYPE_CONTROLE)
    date_controle = models.DateField()
    technicien = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    valeur_cible = models.CharField(max_length=100)
    valeur_obtenue = models.CharField(max_length=100)
    resultat = models.CharField(max_length=20, choices=RESULTAT)
    observations = models.TextField(blank=True)
    document = models.FileField(upload_to='controle_qualite/', blank=True)
    
    def __str__(self):
        return f"{self.analyse.nom} - {self.date_controle}"


class RendezVous(models.Model):
    STATUT_CHOICES = [
        ('programme', 'Programmé'),
        ('confirme', 'Confirmé'),
        ('arrive', 'Patient arrivé'),
        ('prelevement', 'Prélèvement effectué'),
        ('termine', 'Terminé'),
        ('annule', 'Annulé'),
        ('reporte', 'Reporté'),
    ]
    
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='rendezvous')
    analyses = models.ManyToManyField(Analyse, related_name='rendezvous')
    medecin_prescripteur = models.ForeignKey(MedecinPrescripteur, on_delete=models.SET_NULL, null=True, blank=True)
    date = models.DateField()
    heure_debut = models.TimeField()
    heure_fin = models.TimeField()
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='programme')
    notes = models.TextField(blank=True)
    besoin_specifique = models.TextField(blank=True, help_text="Besoin spécifique (jeûne, etc.)")
    cree_le = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"RDV {self.patient} - {self.date} {self.heure_debut}"
    
    class Meta:
        ordering = ['date', 'heure_debut']


class Presence(models.Model):
    personnel = models.ForeignKey(User, on_delete=models.CASCADE, related_name='presences')
    date = models.DateField(auto_now_add=True)
    heure_arrivee = models.TimeField()
    heure_depart = models.TimeField(null=True, blank=True)
    present = models.BooleanField(default=True)
    
    class Meta:
        unique_together = ['personnel', 'date']


class ContratPersonnel(models.Model):
    TYPE_CONTRAT = [
        ('CDI', 'CDI'),
        ('CDD', 'CDD'),
        ('STAGE', 'Stage'),
        ('PRESTATION', 'Prestation'),
    ]
    
    personnel = models.OneToOneField(User, on_delete=models.CASCADE, related_name='contrat')
    type_contrat = models.CharField(max_length=20, choices=TYPE_CONTRAT)
    date_debut = models.DateField()
    date_fin = models.DateField(null=True, blank=True)
    salaire_base = models.DecimalField(max_digits=12, decimal_places=2)
    taux_horaire = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    avantages = models.TextField(blank=True)
    actif = models.BooleanField(default=True)


class FeuillePaie(models.Model):
    STATUT_PAIE = [
        ('brouillon', 'Brouillon'),
        ('valide', 'Validé'),
        ('paye', 'Payé'),
    ]
    
    personnel = models.ForeignKey(User, on_delete=models.CASCADE, related_name='feuilles_paie')
    mois = models.IntegerField()
    annee = models.IntegerField()
    salaire_base = models.DecimalField(max_digits=12, decimal_places=2)
    heures_travaillees = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    heures_sup = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    prime_presence = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    prime_performance = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    avantages = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_brut = models.DecimalField(max_digits=12, decimal_places=2)
    cotisations = models.DecimalField(max_digits=10, decimal_places=2)
    total_net = models.DecimalField(max_digits=12, decimal_places=2)
    statut = models.CharField(max_length=20, choices=STATUT_PAIE, default='brouillon')
    date_paiement = models.DateField(null=True, blank=True)
    reference_paiement = models.CharField(max_length=50, blank=True)
    
    class Meta:
        unique_together = ['personnel', 'mois', 'annee']


class IndicateurPerformance(models.Model):
    personnel = models.ForeignKey(User, on_delete=models.CASCADE, related_name='performances')
    mois = models.IntegerField()
    annee = models.IntegerField()
    nb_analyses = models.IntegerField(default=0)
    nb_patients = models.IntegerField(default=0)
    ca_genere = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    taux_occupation = models.DecimalField(max_digits=5, decimal_places=2, help_text="Pourcentage")
    qualite_notes = models.IntegerField(default=0, help_text="Note sur 10")
    prime_performance = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    class Meta:
        unique_together = ['personnel', 'mois', 'annee']

class StatistiqueMensuelle(models.Model):
    mois = models.IntegerField()
    annee = models.IntegerField()
    total_analyses = models.IntegerField(default=0)
    total_patients = models.IntegerField(default=0)
    total_rendezvous = models.IntegerField(default=0)
    ca_total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    class Meta:
        unique_together = ['mois', 'annee']
        ordering = ['-annee', '-mois']
    
    def __str__(self):
        return f"Statistiques {self.mois}/{self.annee}"
