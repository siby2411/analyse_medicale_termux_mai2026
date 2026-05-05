#!/bin/bash
LOG_DIR="/root/logs_apps"
mkdir -p $LOG_DIR

echo "🧹 Nettoyage des processus..."
pkill -9 python3; pkill -9 cloudflared
sleep 5

# Fonction de lancement robuste
lancer_service() {
    local chemin=$1; local port=$2; local nom=$3
    if [ -d "$chemin" ]; then
        echo "🚀 Démarrage de $nom (Port $port)..."
        cd "$chemin"
        # Utilisation du python du venv pour garantir les modules installés
        nohup ./venv/bin/python manage.py runserver 127.0.0.1:$port --noreload > "$LOG_DIR/$nom.log" 2>&1 &
        sleep 5
        nohup cloudflared tunnel --url http://127.0.0.1:$port > "$LOG_DIR/tunnel_$nom.log" 2>&1 &
        sleep 2
    fi
}

# Lancement séquentiel pour économiser la RAM
lancer_service "/root/analyse_medicale" 5003 "analyses"
lancer_service "/root/cabinet_radiologie" 5004 "radiologie"
lancer_service "/root/clinique_dentaire" 5005 "dentaire"
lancer_service "/root/shared/htdocs/scanner2026" 8000 "scanner"

echo -e "\n✅ Services lancés. Attente des URLs..."
sleep 15
grep -o 'https://[-a-z0-9.]*\.trycloudflare.com' $LOG_DIR/tunnel_*.log | uniq
