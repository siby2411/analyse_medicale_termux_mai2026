from django import forms
from .models import *

class PatientForm(forms.ModelForm):
    first_name = forms.CharField(max_length=150, label="Prénom")
    last_name = forms.CharField(max_length=150, label="Nom")
    phone = forms.CharField(max_length=20, label="Téléphone", required=False)
    email = forms.EmailField(label="Email", required=False)
    
    class Meta:
        model = Patient
        fields = ['date_naissance', 'lieu_naissance', 'sexe', 'groupe_sanguin', 
                  'allergies', 'antecedent_medicaux', 'medecin_traitant', 
                  'assurance', 'numero_secu', 'profession']
        widgets = {
            'date_naissance': forms.DateInput(attrs={'type': 'date'}),
        }
    
    def save(self, commit=True):
        user = User.objects.create_user(
            username=self.cleaned_data['email'] or f"patient_{self.cleaned_data['first_name'].lower()}_{self.cleaned_data['last_name'].lower()}",
            email=self.cleaned_data['email'],
            first_name=self.cleaned_data['first_name'],
            last_name=self.cleaned_data['last_name'],
            phone=self.cleaned_data['phone'],
            role='patient'
        )
        user.set_unusable_password()
        user.save()
        self.instance.user = user
        return super().save(commit)

class AnalyseForm(forms.ModelForm):
    class Meta:
        model = Analyse
        fields = '__all__'

class PrelevementForm(forms.ModelForm):
    analyses = forms.ModelMultipleChoiceField(
        queryset=Analyse.objects.filter(actif=True),
        widget=forms.CheckboxSelectMultiple,
        required=True
    )
    
    class Meta:
        model = Prelevement
        fields = ['patient', 'analyses', 'medecin_prescripteur', 'date_prelevement', 
                  'lieu_prelevement', 'observations']
        widgets = {
            'date_prelevement': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }

class RendezVousForm(forms.ModelForm):
    analyses = forms.ModelMultipleChoiceField(
        queryset=Analyse.objects.filter(actif=True),
        widget=forms.CheckboxSelectMultiple,
        required=True
    )
    
    class Meta:
        model = RendezVous
        fields = ['patient', 'analyses', 'medecin_prescripteur', 'date', 
                  'heure_debut', 'heure_fin', 'notes', 'besoin_specifique']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'heure_debut': forms.TimeInput(attrs={'type': 'time'}),
            'heure_fin': forms.TimeInput(attrs={'type': 'time'}),
        }

class ResultatAnalyseForm(forms.ModelForm):
    class Meta:
        model = ResultatAnalyse
        fields = ['parametre', 'valeur', 'interpretation', 'commentaire']

class FactureForm(forms.ModelForm):
    class Meta:
        model = Facture
        fields = ['remise', 'montant_assurance', 'prise_en_charge_assurance', 
                  'assurance', 'numero_bon_prise_en_charge', 'notes']

class PaiementForm(forms.ModelForm):
    class Meta:
        model = Paiement
        fields = ['montant', 'mode', 'reference', 'commentaire']

class ReactifForm(forms.ModelForm):
    class Meta:
        model = Reactif
        fields = '__all__'
        widgets = {
            'date_expiration': forms.DateInput(attrs={'type': 'date'}),
        }
