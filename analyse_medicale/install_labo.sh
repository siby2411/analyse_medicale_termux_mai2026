#!/bin/bash
# Script d'installation du système de gestion de laboratoire d'analyses médicales
# Version corrigée avec gestion des chemins

set -e

# Variables
PROJECT_NAME="laboratoire_medical"
APP_NAME="core"
DB_NAME="laboratoire_medical"
DB_USER="labo_user"
DB_PASSWORD="momo"
PROJECT_DIR="/root/shared/htdocs/analyse_medicale"
VENV_DIR="$PROJECT_DIR/venv"
DJANGO_PORT=8002

# Fonctions d'affichage
print_step() {
    echo -e "\n\e[1;34m>>> $1\e[0m"
}

print_success() {
    echo -e "\e[1;32m✅ $1\e[0m"
}

# Création du répertoire du projet
print_step "Création du répertoire du projet"
mkdir -p "$PROJECT_DIR"
cd "$PROJECT_DIR"

# Création de l'environnement virtuel
print_step "Création de l'environnement virtuel Python"
python3 -m venv venv
source "$VENV_DIR/bin/activate"

# Installation des paquets Python
print_step "Installation des paquets Python"
pip install --upgrade pip
pip install django psycopg2-binary django-crispy-forms crispy-bootstrap5 weasyprint pillow django-celery-beat

# Création du projet Django
print_step "Création du projet Django"
if [ ! -f "manage.py" ]; then
    django-admin startproject $PROJECT_NAME .
else
    print_step "Projet Django déjà existant"
fi

# Création de l'application
print_step "Création de l'application"
if [ ! -d "$APP_NAME" ]; then
    python manage.py startapp $APP_NAME
else
    print_step "Application core déjà existante"
fi

# Configuration de settings.py
print_step "Configuration de settings.py"
SETTINGS_FILE="$PWD/$PROJECT_NAME/settings.py"

# Vérifier que le fichier existe
if [ ! -f "$SETTINGS_FILE" ]; then
    echo "Erreur: fichier settings.py introuvable"
    exit 1
fi

# Sauvegarde du fichier original
cp "$SETTINGS_FILE" "$SETTINGS_FILE.bak"

# Remplacer la configuration de base de données
sed -i "s/ENGINE': 'django.db.backends.sqlite3/ENGINE': 'django.db.backends.postgresql/" "$SETTINGS_FILE"
sed -i "s/NAME': BASE_DIR \/ 'db.sqlite3/NAME': '$DB_NAME',\n        'USER': '$DB_USER',\n        'PASSWORD': '$DB_PASSWORD',\n        'HOST': 'localhost',\n        'PORT': '5432'/" "$SETTINGS_FILE"

# Ajouter les configurations supplémentaires
cat << EOL >> "$SETTINGS_FILE"

# Configuration spécifique à l'application
INSTALLED_APPS += [
    '$APP_NAME',
    'crispy_forms',
    'crispy_bootstrap5',
]

CRISPY_ALLOWED_TEMPLATE_PACKS = 'bootstrap5'
CRISPY_TEMPLATE_PACK = 'bootstrap5'

# Fichiers statiques et médias
import os
STATIC_URL = '/static/'
STATICFILES_DIRS = [os.path.join(BASE_DIR, 'static')]
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

# Configuration des emails (développement)
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
DEFAULT_FROM_EMAIL = 'Laboratoire Medical <noreply@labo.sn>'

# Fuseau horaire et langue
LANGUAGE_CODE = 'fr-fr'
TIME_ZONE = 'Africa/Dakar'
USE_I18N = True
USE_L10N = True
USE_TZ = True

# Authentification personnalisée
AUTH_USER_MODEL = '$APP_NAME.User'

LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'core:dashboard'
LOGOUT_REDIRECT_URL = 'login'
EOL

# Création des modèles
print_step "Création des modèles"
cat > "$APP_NAME/models.py" << 'MODEL_EOF'
[CONTENU DES MODÈLES IDENTIQUE À PRÉCÉDENT]
MODEL_EOF

# Création de l'administration
print_step "Création de l'administration"
cat > "$APP_NAME/admin.py" << 'ADMIN_EOF'
[CONTENU DE ADMIN.PY IDENTIQUE À PRÉCÉDENT]
ADMIN_EOF

# Création des formulaires
print_step "Création des formulaires"
cat > "$APP_NAME/forms.py" << 'FORMS_EOF'
[CONTENU DE FORMS.PY IDENTIQUE À PRÉCÉDENT]
FORMS_EOF

# Création des vues (simplifiées pour l'installation)
print_step "Création des vues"
cat > "$APP_NAME/views.py" << 'VIEWS_EOF'
[CONTENU DE VIEWS.PY IDENTIQUE À PRÉCÉDENT]
VIEWS_EOF

# Création des URLs
print_step "Création des URLs"
cat > "$APP_NAME/urls.py" << 'URLS_EOF'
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
URLS_EOF

# Intégration des URLs du projet
print_step "Configuration des URLs principales"
PROJECT_URLS="$PWD/$PROJECT_NAME/urls.py"
if [ -f "$PROJECT_URLS" ]; then
    sed -i "s/from django.urls import path/from django.urls import path, include/" "$PROJECT_URLS"
    if ! grep -q "include('core.urls')" "$PROJECT_URLS"; then
        sed -i "s/urlpatterns = \[/urlpatterns = [\n    path('', include('core.urls')),\n    path('accounts\/', include('django.contrib.auth.urls')),/" "$PROJECT_URLS"
    fi
fi

# Création des dossiers templates
print_step "Création des templates"
mkdir -p "$APP_NAME/templates/core"

# Template de base
cat > "$APP_NAME/templates/core/base.html" << 'BASE_EOF'
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Laboratoire Médical | {% block title %}{% endblock %}</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    {% load static %}
    {% block extra_css %}{% endblock %}
</head>
<body>
    <!-- Bannière supérieure -->
    <div class="bg-dark text-white py-2">
        <div class="container d-flex justify-content-between align-items-center">
            <div>
                <img src="{% static 'images/logo.png' %}" alt="Logo Laboratoire" height="40">
                <span class="ms-3">Laboratoire d'Analyses Médicales</span>
            </div>
            <div>
                <span class="me-3">Omega informatique CONSULTING</span>
                <i class="fas fa-phone"></i> +221 33 123 45 67
            </div>
        </div>
    </div>
    
    <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
        <div class="container-fluid">
            <a class="navbar-brand" href="{% url 'core:dashboard' %}">Laboratoire</a>
            <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
                <span class="navbar-toggler-icon"></span>
            </button>
            <div class="collapse navbar-collapse" id="navbarNav">
                <ul class="navbar-nav me-auto">
                    <li class="nav-item"><a class="nav-link" href="{% url 'core:dashboard' %}">Dashboard</a></li>
                    <li class="nav-item"><a class="nav-link" href="{% url 'core:patient_list' %}">Patients</a></li>
                    <li class="nav-item"><a class="nav-link" href="{% url 'core:analyse_list' %}">Analyses</a></li>
                    <li class="nav-item"><a class="nav-link" href="{% url 'core:prelevement_create' %}">Prélèvement</a></li>
                    <li class="nav-item"><a class="nav-link" href="{% url 'core:rdv_create' %}">Rendez-vous</a></li>
                    <li class="nav-item"><a class="nav-link" href="{% url 'core:facture_list' %}">Factures</a></li>
                    <li class="nav-item"><a class="nav-link" href="{% url 'core:rapport_financier' %}">Rapports</a></li>
                </ul>
                <ul class="navbar-nav">
                    <li class="nav-item"><span class="navbar-text text-white">{{ user.get_full_name }}</span></li>
                    <li class="nav-item"><a class="nav-link" href="{% url 'logout' %}">Déconnexion</a></li>
                </ul>
            </div>
        </div>
    </nav>
    <div class="container mt-4">
        {% if messages %}
            {% for message in messages %}
                <div class="alert alert-{{ message.tags }} alert-dismissible fade show">
                    {{ message }}
                    <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                </div>
            {% endfor %}
        {% endif %}
        {% block content %}{% endblock %}
    </div>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    {% block extra_js %}{% endblock %}
</body>
</html>
BASE_EOF

# Template dashboard simplifié
cat > "$APP_NAME/templates/core/dashboard.html" << 'DASH_EOF'
{% extends 'core/base.html' %}
{% block title %}Tableau de bord{% endblock %}
{% block content %}
<h1 class="mb-4">Tableau de bord - Laboratoire Médical</h1>

<div class="row">
    <div class="col-md-3">
        <div class="card text-white bg-info mb-3">
            <div class="card-header">Patients</div>
            <div class="card-body"><h3>{{ total_patients }}</h3></div>
        </div>
    </div>
    <div class="col-md-3">
        <div class="card text-white bg-success mb-3">
            <div class="card-header">Analyses</div>
            <div class="card-body"><h3>{{ total_analyses }}</h3></div>
        </div>
    </div>
    <div class="col-md-3">
        <div class="card text-white bg-warning mb-3">
            <div class="card-header">Prélèvements aujourd'hui</div>
            <div class="card-body"><h3>{{ total_prelevements_ajd }}</h3></div>
        </div>
    </div>
    <div class="col-md-3">
        <div class="card text-white bg-danger mb-3">
            <div class="card-header">CA Mois</div>
            <div class="card-body"><h3>{{ ca_mois }} FCFA</h3></div>
        </div>
    </div>
</div>

<div class="row mt-4">
    <div class="col-md-6">
        <div class="card">
            <div class="card-header bg-warning">Analyses en attente</div>
            <div class="card-body">
                <table class="table">
                    <thead>
                        <tr>
                            <th>Analyse</th>
                            <th>Patient</th>
                            <th>Statut</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for analyse in analyses_urgentes %}
                        <tr>
                            <td>{{ analyse.analyse.nom }}</td>
                            <td>{{ analyse.prelevement.patient.user.get_full_name }}</td>
                            <td><span class="badge bg-warning">{{ analyse.get_statut_display }}</span></td>
                        </tr>
                        {% empty %}
                        <tr><td colspan="3">Aucune analyse en attente</td></tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </div>
    <div class="col-md-6">
        <div class="card">
            <div class="card-header bg-danger">Stock faible</div>
            <div class="card-body">
                <table class="table">
                    <thead>
                        <tr>
                            <th>Réactif</th>
                            <th>Stock</th>
                            <th>Seuil</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for reactif in stock_faible %}
                        <tr>
                            <td>{{ reactif.nom }}</td>
                            <td>{{ reactif.stock_actuel }}</td>
                            <td>{{ reactif.stock_minimum }}</td>
                        </tr>
                        {% empty %}
                        <tr><td colspan="3">Stock suffisant</td></tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</div>
{% endblock %}
DASH_EOF

# Template patient list
cat > "$APP_NAME/templates/core/patient_list.html" << 'PATIENT_EOF'
{% extends 'core/base.html' %}
{% block title %}Patients{% endblock %}
{% block content %}
<h2>Liste des patients</h2>
<a href="{% url 'core:patient_create' %}" class="btn btn-primary mb-3">Nouveau patient</a>
<table class="table table-striped">
    <thead>
        <tr>
            <th>Code</th>
            <th>Nom</th>
            <th>Prénom</th>
            <th>Téléphone</th>
            <th>Assurance</th>
        </tr>
    </thead>
    <tbody>
        {% for patient in patients %}
        <tr>
            <td>{{ patient.code_patient }}</td>
            <td>{{ patient.user.last_name }}</td>
            <td>{{ patient.user.first_name }}</td>
            <td>{{ patient.user.phone }}</td>
            <td>{{ patient.assurance|default:"-" }}</td>
        </tr>
        {% empty %}
        <tr><td colspan="5">Aucun patient</td></tr>
        {% endfor %}
    </tbody>
</table>
{% endblock %}
PATIENT_EOF

# Création des dossiers statiques
print_step "Création des dossiers statiques"
mkdir -p static/images
mkdir -p media/photos
mkdir -p media/comptes_rendus

# Création d'un logo placeholder
echo "LABO" > static/images/logo.png

# Création des migrations
print_step "Exécution des migrations"
cd "$PROJECT_DIR"
python manage.py makemigrations
python manage.py migrate

# Création du superutilisateur
print_step "Création du superutilisateur"
echo "Veuillez créer un superutilisateur pour l'administration :"
python manage.py createsuperuser

# Finalisation
print_success "Installation terminée avec succès !"
echo ""
echo "📁 Projet : $PROJECT_DIR"
echo "🚀 Pour lancer le serveur :"
echo "   cd $PROJECT_DIR"
echo "   source venv/bin/activate"
echo "   python manage.py runserver $DJANGO_PORT"
echo ""
echo "🌐 Accès : http://127.0.0.1:$DJANGO_PORT"
echo "🔑 Admin : http://127.0.0.1:$DJANGO_PORT/admin"
