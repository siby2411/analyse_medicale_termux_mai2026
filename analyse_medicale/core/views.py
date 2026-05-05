from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import TemplateView, ListView, DetailView, CreateView, UpdateView, DeleteView
from django.views.generic.base import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.contrib import messages
from django.db.models import Q, Count, Sum, F
from datetime import date, timedelta
from .models import *
from .forms import *

class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "core/dashboard.html"
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = date.today()
        
        context['total_patients'] = Patient.objects.count()
        context['total_analyses'] = Analyse.objects.filter(actif=True).count()
        context['total_prelevements_ajd'] = Prelevement.objects.filter(
            date_prelevement__date=today
        ).count()
        context['ca_mois'] = Facture.objects.filter(
            date_emission__month=today.month,
            date_emission__year=today.year,
            reglee=True
        ).aggregate(Sum('total_ttc'))['total_ttc__sum'] or 0
        
        context['analyses_urgentes'] = AnalyseRealisee.objects.filter(
            statut='en_attente'
        ).select_related('analyse', 'prelevement__patient')[:10]
        
        context['stock_faible'] = Reactif.objects.filter(
            stock_actuel__lte=F('stock_minimum')
        )[:5]
        
        context['prochains_rdv'] = RendezVous.objects.filter(
            date__gte=today
        ).order_by('date', 'heure_debut')[:10]
        
        return context

class PatientListView(LoginRequiredMixin, ListView):
    model = Patient
    template_name = 'core/patient_list.html'
    context_object_name = 'patients'

class PatientCreateView(LoginRequiredMixin, CreateView):
    model = Patient
    form_class = PatientForm
    template_name = 'core/patient_form.html'
    success_url = reverse_lazy('core:patient_list')
    
    def form_valid(self, form):
        messages.success(self.request, "Patient créé avec succès")
        return super().form_valid(form)

class AnalyseListView(LoginRequiredMixin, ListView):
    model = Analyse
    template_name = 'core/analyse_list.html'
    context_object_name = 'analyses'

class PrelevementCreateView(LoginRequiredMixin, CreateView):
    model = Prelevement
    form_class = PrelevementForm
    template_name = 'core/prelevement_form.html'
    success_url = reverse_lazy('core:dashboard')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['patients'] = Patient.objects.all()
        context['analyses'] = Analyse.objects.filter(actif=True)
        context['medecins'] = MedecinPrescripteur.objects.filter(actif=True)
        return context
    
    def form_valid(self, form):
        prelevement = form.save(commit=False)
        prelevement.save()
        form.save_m2m()
        for analyse in form.cleaned_data['analyses']:
            AnalyseRealisee.objects.create(
                prelevement=prelevement,
                analyse=analyse,
                statut='en_attente'
            )
        messages.success(self.request, "Prélèvement enregistré avec succès")
        return redirect('core:prelevement_detail', pk=prelevement.pk)

class PrelevementDetailView(LoginRequiredMixin, DetailView):
    model = Prelevement
    template_name = 'core/prelevement_detail.html'
    context_object_name = 'prelevement'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['analyses_realisees'] = self.object.analyses_realisees.all()
        return context

class RendezVousCreateView(LoginRequiredMixin, CreateView):
    model = RendezVous
    form_class = RendezVousForm
    template_name = 'core/rdv_form.html'
    success_url = reverse_lazy('core:dashboard')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['patients'] = Patient.objects.all()
        context['analyses'] = Analyse.objects.filter(actif=True)
        context['medecins'] = MedecinPrescripteur.objects.filter(actif=True)
        return context
    
    def form_valid(self, form):
        messages.success(self.request, "Rendez-vous créé avec succès")
        return super().form_valid(form)

class FactureListView(LoginRequiredMixin, ListView):
    model = Facture
    template_name = 'core/facture_list.html'
    context_object_name = 'factures'

class RapportFinancierView(LoginRequiredMixin, TemplateView):
    template_name = 'core/rapport_financier.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        annee = int(self.request.GET.get('annee', date.today().year))
        mois = int(self.request.GET.get('mois', date.today().month))
        
        context['ca_mensuel'] = Facture.objects.filter(
            date_emission__month=mois,
            date_emission__year=annee,
            reglee=True
        ).aggregate(Sum('total_ttc'))['total_ttc__sum'] or 0
        
        context['ca_annuel'] = Facture.objects.filter(
            date_emission__year=annee,
            reglee=True
        ).aggregate(Sum('total_ttc'))['total_ttc__sum'] or 0
        
        context['mois'] = mois
        context['annee'] = annee
        
        return context

class FactureCreateView(LoginRequiredMixin, CreateView):
    model = Facture
    form_class = FactureForm
    template_name = 'core/facture_form.html'
    success_url = reverse_lazy('core:facture_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['patients'] = Patient.objects.all()
        context['prelevements'] = Prelevement.objects.all()
        return context
    
    def form_valid(self, form):
        messages.success(self.request, "Facture créée avec succès")
        return super().form_valid(form)

class FactureDetailView(LoginRequiredMixin, DetailView):
    model = Facture
    template_name = 'core/facture_detail.html'
    context_object_name = 'facture'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['paiements'] = self.object.paiements.all()
        return context

class FactureUpdateView(LoginRequiredMixin, UpdateView):
    model = Facture
    form_class = FactureForm
    template_name = 'core/facture_form.html'
    success_url = reverse_lazy('core:facture_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['patients'] = Patient.objects.all()
        context['prelevements'] = Prelevement.objects.all()
        return context
    
    def form_valid(self, form):
        messages.success(self.request, "Facture modifiée avec succès")
        return super().form_valid(form)

class FactureDeleteView(LoginRequiredMixin, DeleteView):
    model = Facture
    template_name = 'core/confirm_delete.html'
    success_url = reverse_lazy('core:facture_list')
    
    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Facture supprimée")
        return super().delete(request, *args, **kwargs)

class PaiementCreateView(LoginRequiredMixin, CreateView):
    model = Paiement
    form_class = PaiementForm
    template_name = 'core/paiement_form.html'
    
    def dispatch(self, request, *args, **kwargs):
        self.facture = get_object_or_404(Facture, pk=kwargs['facture_pk'])
        return super().dispatch(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['facture'] = self.facture
        return context
    
    def form_valid(self, form):
        form.instance.facture = self.facture
        form.instance.encaisse_par = self.request.user
        messages.success(self.request, "Paiement enregistré avec succès")
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('core:facture_detail', kwargs={'pk': self.facture.pk})

class RendezVousListView(LoginRequiredMixin, ListView):
    model = RendezVous
    template_name = 'core/rdv_list.html'
    context_object_name = 'rdvs'
    
    def get_queryset(self):
        return RendezVous.objects.all().order_by('-date', '-heure_debut')

class RendezVousDetailView(LoginRequiredMixin, DetailView):
    model = RendezVous
    template_name = 'core/rdv_detail.html'
    context_object_name = 'rdv'

class PrelevementListView(LoginRequiredMixin, ListView):
    model = Prelevement
    template_name = 'core/prelevement_list.html'
    context_object_name = 'prelevements'
    
    def get_queryset(self):
        return Prelevement.objects.all().order_by('-date_prelevement')

# ========== RAPPORT MENSUEL PDF ==========
from django.http import HttpResponse
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
import io
from datetime import datetime

class RapportMensuelPDFView(LoginRequiredMixin, View):
    def get(self, request, mois, annee):
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
        
        elements = []
        styles = getSampleStyleSheet()
        
        # Titre
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=1,
            textColor=colors.HexColor('#0055a5')
        )
        
        mois_noms = ['Janvier', 'Février', 'Mars', 'Avril', 'Mai', 'Juin', 
                     'Juillet', 'Août', 'Septembre', 'Octobre', 'Novembre', 'Décembre']
        
        elements.append(Paragraph(f"LABORATOIRE MÉDICAL", title_style))
        elements.append(Paragraph(f"Rapport Mensuel - {mois_noms[mois-1]} {annee}", styles['Heading2']))
        elements.append(Spacer(1, 0.3*inch))
        
        # Statistiques générales
        total_analyses = AnalyseRealisee.objects.filter(
            date_debut__month=mois,
            date_debut__year=annee
        ).count()
        
        total_rdv = RendezVous.objects.filter(
            date__month=mois,
            date__year=annee
        ).count()
        
        ca_mensuel = Facture.objects.filter(
            date_emission__month=mois,
            date_emission__year=annee,
            reglee=True
        ).aggregate(Sum('total_ttc'))['total_ttc__sum'] or 0
        
        data_stats = [
            ['Indicateur', 'Valeur'],
            ['Nombre d\'analyses', str(total_analyses)],
            ['Nombre de rendez-vous', str(total_rdv)],
            ['Chiffre d\'affaires', f"{ca_mensuel:,.0f} FCFA"],
            ['Moyenne par jour', f"{ca_mensuel//30:,.0f} FCFA"],
        ]
        
        table_stats = Table(data_stats, colWidths=[200, 200])
        table_stats.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0055a5')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(Paragraph("Statistiques générales", styles['Heading3']))
        elements.append(Spacer(1, 0.2*inch))
        elements.append(table_stats)
        elements.append(Spacer(1, 0.5*inch))
        
        # Top analyses par type
        top_analyses = AnalyseRealisee.objects.filter(
            date_debut__month=mois,
            date_debut__year=annee
        ).values('analyse__nom').annotate(
            total=Count('id')
        ).order_by('-total')[:10]
        
        data_top = [['Analyse', 'Nombre']]
        for item in top_analyses:
            data_top.append([item['analyse__nom'], str(item['total'])])
        
        table_top = Table(data_top, colWidths=[300, 100])
        table_top.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#28a745')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(Paragraph("Top 10 des analyses", styles['Heading3']))
        elements.append(Spacer(1, 0.2*inch))
        elements.append(table_top)
        elements.append(Spacer(1, 0.5*inch))
        
        # Top patients
        top_patients = Facture.objects.filter(
            date_emission__month=mois,
            date_emission__year=annee
        ).values('patient__user__first_name', 'patient__user__last_name').annotate(
            total=Sum('total_ttc')
        ).order_by('-total')[:5]
        
        data_patients = [['Patient', 'Montant total']]
        for p in top_patients:
            data_patients.append([
                f"{p['patient__user__first_name']} {p['patient__user__last_name']}",
                f"{p['total']:,.0f} FCFA"
            ])
        
        table_patients = Table(data_patients, colWidths=[250, 150])
        table_patients.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#dc3545')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(Paragraph("Top 5 patients (CA généré)", styles['Heading3']))
        elements.append(Spacer(1, 0.2*inch))
        elements.append(table_patients)
        elements.append(Spacer(1, 0.5*inch))
        
        # Pied de page
        elements.append(Paragraph(f"Rapport généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')}", styles['Italic']))
        
        doc.build(elements)
        
        pdf = buffer.getvalue()
        buffer.close()
        
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="rapport_mensuel_{mois}_{annee}.pdf"'
        response.write(pdf)
        
        return response


# ========== RAPPORT PAR TYPE D'EXAMEN ==========
class RapportTypeExamenView(LoginRequiredMixin, TemplateView):
    template_name = 'core/rapport_type_examen.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Statistiques par catégorie
        categories = CategorieAnalyse.objects.all()
        stats_categories = []
        
        for cat in categories:
            analyses = Analyse.objects.filter(categorie=cat)
            nb_analyses = AnalyseRealisee.objects.filter(analyse__in=analyses).count()
            ca_genere = sum(ar.analyse.prix for ar in AnalyseRealisee.objects.filter(analyse__in=analyses))
            
            stats_categories.append({
                'categorie': cat.nom,
                'nb_analyses': nb_analyses,
                'ca_genere': ca_genere,
                'pourcentage': 0  # Sera calculé plus tard
            })
        
        # Calculer les pourcentages
        total_analyses = sum(s['nb_analyses'] for s in stats_categories)
        for stat in stats_categories:
            if total_analyses > 0:
                stat['pourcentage'] = round((stat['nb_analyses'] / total_analyses) * 100, 1)
        
        context['stats_categories'] = stats_categories
        
        # Analyses les plus fréquentes
        top_analyses = AnalyseRealisee.objects.values(
            'analyse__nom', 'analyse__prix'
        ).annotate(
            total=Count('id')
        ).order_by('-total')[:10]
        
        context['top_analyses'] = top_analyses
        
        return context


# ========== RECHERCHE DE FACTURES ==========
class RechercheFactureView(LoginRequiredMixin, ListView):
    model = Facture
    template_name = 'core/recherche_facture.html'
    context_object_name = 'factures'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = Facture.objects.all().order_by('-date_emission')
        
        # Recherche par numéro de facture
        numero = self.request.GET.get('numero')
        if numero:
            queryset = queryset.filter(numero_facture__icontains=numero)
        
        # Recherche par patient
        patient = self.request.GET.get('patient')
        if patient:
            queryset = queryset.filter(
                Q(patient__user__first_name__icontains=patient) |
                Q(patient__user__last_name__icontains=patient) |
                Q(patient__code_patient__icontains=patient)
            )
        
        # Filtre par statut
        statut = self.request.GET.get('statut')
        if statut == 'payee':
            queryset = queryset.filter(reglee=True)
        elif statut == 'impayee':
            queryset = queryset.filter(reglee=False)
        
        # Filtre par période
        date_debut = self.request.GET.get('date_debut')
        date_fin = self.request.GET.get('date_fin')
        if date_debut:
            queryset = queryset.filter(date_emission__gte=date_debut)
        if date_fin:
            queryset = queryset.filter(date_emission__lte=date_fin)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_params'] = self.request.GET
        return context

# ========== RAPPORT PAR TYPE D'EXAMEN (corrigé) ==========
class RapportTypeExamenView(LoginRequiredMixin, TemplateView):
    template_name = 'core/rapport_type_examen.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from datetime import date
        context['today'] = date.today()
        
        # Statistiques par catégorie
        categories = CategorieAnalyse.objects.all()
        stats_categories = []
        
        for cat in categories:
            analyses = Analyse.objects.filter(categorie=cat)
            nb_analyses = AnalyseRealisee.objects.filter(analyse__in=analyses).count()
            ca_genere = sum(ar.analyse.prix for ar in AnalyseRealisee.objects.filter(analyse__in=analyses) if ar.analyse.prix)
            
            stats_categories.append({
                'categorie': cat.nom,
                'nb_analyses': nb_analyses,
                'ca_genere': ca_genere,
                'pourcentage': 0
            })
        
        # Calculer les pourcentages
        total_analyses = sum(s['nb_analyses'] for s in stats_categories)
        for stat in stats_categories:
            if total_analyses > 0:
                stat['pourcentage'] = round((stat['nb_analyses'] / total_analyses) * 100, 1)
        
        context['stats_categories'] = stats_categories
        
        # Analyses les plus fréquentes
        top_analyses = AnalyseRealisee.objects.values(
            'analyse__nom', 'analyse__prix'
        ).annotate(
            total=Count('id')
        ).order_by('-total')[:10]
        
        context['top_analyses'] = top_analyses
        
        return context
