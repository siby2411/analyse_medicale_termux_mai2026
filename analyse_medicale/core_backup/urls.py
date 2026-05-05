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
    path('prelevements/ajouter/', views.PrelevementCreateView.as_view(), name='prelevement_create'),
    path('prelevements/<int:pk>/', views.PrelevementDetailView.as_view(), name='prelevement_detail'),
    
    # Rendez-vous
    path('rendezvous/ajouter/', views.RendezVousCreateView.as_view(), name='rdv_create'),
    
    # Factures
    path('factures/', views.FactureListView.as_view(), name='facture_list'),
    
    # Rapports
    path('rapports/financier/', views.RapportFinancierView.as_view(), name='rapport_financier'),
]
