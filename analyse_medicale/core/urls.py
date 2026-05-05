from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.DashboardView.as_view(), name='dashboard'),
    
    # Patients
    path('patients/', views.PatientListView.as_view(), name='patient_list'),
    path('patients/ajouter/', views.PatientCreateView.as_view(), name='patient_create'),
    
    # Analyses
    path('analyses/', views.AnalyseListView.as_view(), name='analyse_list'),
    
    # Prélèvements
    path('prelevements/', views.PrelevementListView.as_view(), name='prelevement_list'),
    path('prelevements/ajouter/', views.PrelevementCreateView.as_view(), name='prelevement_create'),
    path('prelevements/<int:pk>/', views.PrelevementDetailView.as_view(), name='prelevement_detail'),
    
    # Rendez-vous
    path('rendezvous/', views.RendezVousListView.as_view(), name='rdv_list'),
    path('rendezvous/ajouter/', views.RendezVousCreateView.as_view(), name='rdv_create'),
    path('rendezvous/<int:pk>/', views.RendezVousDetailView.as_view(), name='rdv_detail'),
    
    # Factures
    path('factures/', views.FactureListView.as_view(), name='facture_list'),
    path('factures/ajouter/', views.FactureCreateView.as_view(), name='facture_create'),
    path('factures/<int:pk>/', views.FactureDetailView.as_view(), name='facture_detail'),
    path('factures/<int:pk>/modifier/', views.FactureUpdateView.as_view(), name='facture_update'),
    path('factures/<int:pk>/supprimer/', views.FactureDeleteView.as_view(), name='facture_delete'),
    
    # Paiements
    path('factures/<int:facture_pk>/paiement/', views.PaiementCreateView.as_view(), name='paiement_create'),
    
    # Rapports PDF
    path('rapports/mensuel/<int:mois>/<int:annee>/', views.RapportMensuelPDFView.as_view(), name='rapport_mensuel_pdf'),
    path('rapports/type-examen/', views.RapportTypeExamenView.as_view(), name='rapport_type_examen'),
    
    # Recherche de factures
    path('factures/recherche/', views.RechercheFactureView.as_view(), name='recherche_facture'),
    
    # Rapports financiers (ancien)
    path('rapports/financier/', views.RapportFinancierView.as_view(), name='rapport_financier'),
]
