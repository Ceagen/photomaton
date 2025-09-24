import paramiko
import json
import sqlite3
import pandas as pd
from datetime import datetime

# --- CONFIGURATION ---
DATABASE_FILE = 'photomatons_status.db'
CONFIG_FILE = 'monitor.json'
PAPER_LOW_THRESHOLD = 50 # Seuil pour l'alerte de pénurie

# --- FONCTIONS ---

def send_alert(booth_name, paper_level):
    """Fonction d'alerte (à personnaliser)."""
    print(f"🚨 ALERTE PÉNURIE ! 🚨")
    print(f"Le photomaton '{booth_name}' a un niveau de papier bas : {paper_level} impressions restantes.")
    # Ici, vous pourriez envoyer un email, un SMS, une notif Telegram, etc.

def setup_database():
    """Crée la table de la base de données si elle n'existe pas."""
    conn = sqlite3.connect(DATABASE_FILE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS status (
            nom TEXT PRIMARY KEY,
            ip TEXT,
            niveau_papier INTEGER,
            derniere_verif TEXT,
            statut TEXT
        )
    ''')
    conn.commit()
    conn.close()

def update_status_in_db(booth_info, paper_level=None, status="OK"):
    """Met à jour les informations d'un photomaton dans la BDD."""
    conn = sqlite3.connect(DATABASE_FILE)
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    # Prépare les données à insérer ou mettre à jour
    if status == "Éteint" and paper_level is None:
        # Si la machine est éteinte, on met juste à jour le statut sans toucher au niveau de papier
        # On va chercher le dernier niveau connu pour ne pas l'écraser
        last_known_level = pd.read_sql(f"SELECT niveau_papier FROM status WHERE nom='{booth_info['nom']}'", conn)
        if not last_known_level.empty:
            paper_level = last_known_level.iloc[0]['niveau_papier']

    # Utilisation de pandas pour simplifier l'écriture (INSERT ou REPLACE)
    df = pd.DataFrame([{
        'nom': booth_info['nom'],
        'ip': booth_info['ip'],
        'niveau_papier': paper_level,
        'derniere_verif': now,
        'statut': status
    }])
    df.to_sql('status', conn, if_exists='replace', index=False, dtype={'nom': 'TEXT PRIMARY KEY'})
    conn.close()

def check_booth(booth_info):
    """Se connecte à un photomaton et récupère le niveau de papier."""
    print(f"Vérification de '{booth_info['nom']}' ({booth_info['ip']})...")
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        ssh.connect(booth_info['ip'], username=booth_info['user'], port=22, timeout=5, passphrase="nofilterbooth")
        
        # Exécute le script à distance
        stdin, stdout, stderr = ssh.exec_command(f"python3 {booth_info['script_path']}")
        
        output = stdout.read().decode().strip()
        errors = stderr.read().decode().strip()

        if errors:
            print(f"  -> Erreur sur '{booth_info['nom']}': {errors}")
            update_status_in_db(booth_info, status="Erreur script")
            return

        paper_level = int(output)
        print(f"  -> Niveau de papier : {paper_level}")
        update_status_in_db(booth_info, paper_level, status="En ligne")
        
        # Vérification du seuil d'alerte
        if paper_level < PAPER_LOW_THRESHOLD:
            send_alert(booth_info['nom'], paper_level)

    except Exception as e:
        # Affiche l'erreur technique précise
        print(f"  -> ERREUR DÉTAILLÉE pour '{booth_info['nom']}': {e}") 
        update_status_in_db(booth_info, status="Éteint")
        
    finally:
        ssh.close()

# --- SCRIPT PRINCIPAL ---

if __name__ == "__main__":
    setup_database()
    
    with open(CONFIG_FILE, 'r') as f:
        config = json.load(f)
        
    for booth in config['photomatons']:
        check_booth(booth)

    print("\n--- État actuel de tous les photomatons ---")
    conn = sqlite3.connect(DATABASE_FILE)
    df = pd.read_sql('SELECT * FROM status', conn)
    print(df.to_string())
    conn.close()