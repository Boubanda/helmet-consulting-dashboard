"""
Génération de données fictives pour la base Helmet Consulting
Crée des données réalistes pour consultants, clients, projets, factures et tickets
"""

import sys
import random
from datetime import datetime, timedelta
from pathlib import Path
from decimal import Decimal

# Ajouter le dossier parent au path
sys.path.append(str(Path(__file__).parent.parent))

try:
    import mysql.connector
    from faker import Faker
    from tqdm import tqdm
    from colorama import Fore, Style, init
    from database.config import DB_CONFIG
    init(autoreset=True)
except ImportError as e:
    print("❌ Erreur d'importation:", e)
    print("Installe les dépendances: pip install -r requirements.txt")
    sys.exit(1)

# Initialiser Faker en français
fake = Faker('fr_FR')
random.seed(42)  # Pour avoir des données reproductibles

# ===================================
# DONNÉES DE RÉFÉRENCE
# ===================================

POSTES_CONSULTANTS = [
    'Data Analyst', 'Data Scientist', 'Data Engineer', 
    'Business Analyst', 'Consultant BI', 'Data Architect',
    'ML Engineer', 'Analytics Engineer', 'Chief Data Officer'
]

SECTEURS_ACTIVITE = [
    'Finance', 'Retail', 'Santé', 'E-commerce', 'Industrie',
    'Assurance', 'Telecom', 'Transport', 'Energie', 'Immobilier'
]

TAILLES_ENTREPRISE = ['startup', 'PME', 'ETI', 'grand_compte']

TYPES_PROJET = ['conseil', 'audit', 'developpement', 'formation', 'support']

PRIORITES_PROJETS = ['basse', 'moyenne', 'haute', 'critique']
PRIORITES_TICKETS = ['basse', 'moyenne', 'haute', 'urgente']

CATEGORIES_TICKET = ['technique', 'facturation', 'demande', 'incident', 'autre']

# ===================================
# FONCTIONS DE GÉNÉRATION
# ===================================

def generer_consultants(cursor, nombre=20):
    """Génère des consultants fictifs"""
    print(f"\n{Fore.CYAN}📊 Génération de {nombre} consultants...")
    
    consultants = []
    for _ in tqdm(range(nombre), desc="Consultants"):
        prenom = fake.first_name()
        nom = fake.last_name()
        email = f"{prenom.lower()}.{nom.lower()}@helmet-consulting.fr"
        poste = random.choice(POSTES_CONSULTANTS)
        date_embauche = fake.date_between(start_date='-5y', end_date='today')
        tarif_jour = Decimal(random.randint(400, 1200))
        statut = random.choices(['actif', 'inactif', 'conge'], weights=[85, 10, 5])[0]
        
        consultants.append((nom, prenom, email, poste, date_embauche, tarif_jour, statut))
    
    query = """
        INSERT INTO consultants 
        (nom, prenom, email, poste, date_embauche, tarif_jour, statut)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    cursor.executemany(query, consultants)
    print(f"{Fore.GREEN}✅ {nombre} consultants créés")

def generer_clients(cursor, nombre=30):
    """Génère des clients fictifs"""
    print(f"\n{Fore.CYAN}🏢 Génération de {nombre} clients...")
    
    clients = []
    for _ in tqdm(range(nombre), desc="Clients"):
        nom_entreprise = fake.company()
        secteur = random.choice(SECTEURS_ACTIVITE)
        taille = random.choice(TAILLES_ENTREPRISE)
        date_signature = fake.date_between(start_date='-3y', end_date='today')
        contact_principal = fake.name()
        email_contact = fake.company_email()
        telephone = fake.phone_number()
        adresse = fake.street_address()
        ville = fake.city()
        statut = random.choices(['actif', 'prospect', 'ancien'], weights=[75, 15, 10])[0]
        
        clients.append((nom_entreprise, secteur, taille, date_signature, contact_principal,
                       email_contact, telephone, adresse, ville, 'France', statut))
    
    query = """
        INSERT INTO clients 
        (nom_entreprise, secteur, taille, date_signature, contact_principal, 
         email_contact, telephone, adresse, ville, pays, statut)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    cursor.executemany(query, clients)
    print(f"{Fore.GREEN}✅ {nombre} clients créés")

def generer_projets(cursor, client_ids, nombre=50):
    """Génère des projets fictifs"""
    print(f"\n{Fore.CYAN}📁 Génération de {nombre} projets...")
    
    projets = []
    for _ in tqdm(range(nombre), desc="Projets"):
        nom_projet = f"Mission {fake.catch_phrase()}"
        client_id = random.choice(client_ids)
        description = fake.text(max_nb_chars=200)
        date_debut = fake.date_between(start_date='-2y', end_date='today')
        duree_jours = random.randint(30, 365)
        date_fin = date_debut + timedelta(days=duree_jours)
        budget = Decimal(random.randint(10000, 500000))
        
        # Statut basé sur les dates
        if date_fin < datetime.now().date():
            statut = random.choices(['termine', 'annule'], weights=[90, 10])[0]
        elif date_debut > datetime.now().date():
            statut = 'en_cours'
        else:
            statut = random.choices(['en_cours', 'suspendu'], weights=[85, 15])[0]
        
        type_projet = random.choice(TYPES_PROJET)
        priorite = random.choice(PRIORITES_PROJETS)
        
        projets.append((nom_projet, client_id, description, date_debut, date_fin,
                       budget, statut, type_projet, priorite))
    
    query = """
        INSERT INTO projets 
        (nom_projet, client_id, description, date_debut, date_fin, 
         budget, statut, type_projet, priorite)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    cursor.executemany(query, projets)
    print(f"{Fore.GREEN}✅ {nombre} projets créés")

def generer_affectations(cursor, consultant_ids, projet_ids, nombre=80):
    """Génère des affectations consultants-projets"""
    print(f"\n{Fore.CYAN}👥 Génération de {nombre} affectations...")
    
    affectations = []
    for _ in tqdm(range(nombre), desc="Affectations"):
        consultant_id = random.choice(consultant_ids)
        projet_id = random.choice(projet_ids)
        
        # Récupérer les dates du projet
        cursor.execute("SELECT date_debut, date_fin FROM projets WHERE id = %s", (projet_id,))
        projet_dates = cursor.fetchone()
        
        if projet_dates:
            date_debut = projet_dates[0]
            date_fin_projet = projet_dates[1]
            
            # Date de fin de l'affectation (peut être avant la fin du projet)
            if random.random() < 0.7:  # 70% vont jusqu'à la fin
                date_fin = date_fin_projet
            else:
                jours_travail = random.randint(30, (date_fin_projet - date_debut).days)
                date_fin = date_debut + timedelta(days=jours_travail)
            
            taux_occupation = Decimal(random.choice([25, 50, 75, 100]))
            role_mission = random.choice(['Lead', 'Senior', 'Junior', 'Expert'])
            
            affectations.append((consultant_id, projet_id, date_debut, date_fin,
                               taux_occupation, role_mission))
    
    query = """
        INSERT INTO affectations 
        (consultant_id, projet_id, date_debut, date_fin, taux_occupation, role_mission)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    cursor.executemany(query, affectations)
    print(f"{Fore.GREEN}✅ {nombre} affectations créées")

def generer_factures(cursor, projet_ids, nombre=100):
    """Génère des factures"""
    print(f"\n{Fore.CYAN}💰 Génération de {nombre} factures...")
    
    factures = []
    for i in tqdm(range(nombre), desc="Factures"):
        numero_facture = f"FAC-{datetime.now().year}-{i+1:05d}"
        projet_id = random.choice(projet_ids)
        montant_ht = Decimal(random.randint(5000, 100000))
        tva = montant_ht * Decimal('0.20')
        montant_ttc = montant_ht + tva
        date_emission = fake.date_between(start_date='-2y', end_date='today')
        date_echeance = date_emission + timedelta(days=30)
        
        # Statut et paiement
        if date_echeance < datetime.now().date():
            statut = random.choices(['payee', 'en_retard'], weights=[85, 15])[0]
            if statut == 'payee':
                jours_retard = random.randint(0, 15)
                date_paiement = date_echeance + timedelta(days=jours_retard)
            else:
                date_paiement = None
        else:
            statut = random.choices(['envoyee', 'brouillon'], weights=[80, 20])[0]
            date_paiement = None
        
        mode_paiement = random.choice(['virement', 'cheque', 'cb']) if date_paiement else None
        
        factures.append((numero_facture, projet_id, montant_ht, tva, montant_ttc,
                        date_emission, date_echeance, date_paiement, statut, mode_paiement))
    
    query = """
        INSERT INTO factures 
        (numero_facture, projet_id, montant_ht, tva, montant_ttc, 
         date_emission, date_echeance, date_paiement, statut, mode_paiement)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    cursor.executemany(query, factures)
    print(f"{Fore.GREEN}✅ {nombre} factures créées")

def generer_tickets(cursor, client_ids, projet_ids, consultant_ids, nombre=150):
    """Génère des tickets support"""
    print(f"\n{Fore.CYAN}🎫 Génération de {nombre} tickets support...")
    
    tickets = []
    for i in tqdm(range(nombre), desc="Tickets"):
        numero_ticket = f"TIC-{datetime.now().year}-{i+1:05d}"
        client_id = random.choice(client_ids)
        projet_id = random.choice(projet_ids) if random.random() < 0.8 else None
        sujet = fake.sentence(nb_words=8)
        description = fake.text(max_nb_chars=300)
        statut = random.choices(['nouveau', 'en_cours', 'resolu', 'ferme'], 
                               weights=[10, 20, 40, 30])[0]
        priorite = random.choice(PRIORITES_TICKETS)
        categorie = random.choice(CATEGORIES_TICKET)
        date_creation = fake.date_time_between(start_date='-1y', end_date='now')
        
        # Résolution
        if statut in ['resolu', 'ferme']:
            heures_resolution = random.randint(1, 168)  # 1h à 1 semaine
            date_resolution = date_creation + timedelta(hours=heures_resolution)
            temps_resolution_heures = heures_resolution
            note_satisfaction = random.randint(1, 5)
            commentaire = fake.sentence() if random.random() < 0.6 else None
        else:
            date_resolution = None
            temps_resolution_heures = None
            note_satisfaction = None
            commentaire = None
        
        assigne_a = random.choice(consultant_ids) if random.random() < 0.8 else None
        
        tickets.append((numero_ticket, client_id, projet_id, sujet, description,
                       statut, priorite, categorie, date_creation, date_resolution,
                       temps_resolution_heures, note_satisfaction, commentaire, assigne_a))
    
    query = """
        INSERT INTO tickets_support 
        (numero_ticket, client_id, projet_id, sujet, description, statut, 
         priorite, categorie, date_creation, date_resolution, temps_resolution_heures,
         note_satisfaction, commentaire_satisfaction, assigne_a)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    cursor.executemany(query, tickets)
    print(f"{Fore.GREEN}✅ {nombre} tickets créés")

# ===================================
# FONCTION PRINCIPALE
# ===================================

def main():
    """Fonction principale de génération des données"""
    print(f"\n{Fore.MAGENTA}{'='*60}")
    print(f"{Fore.MAGENTA}🚀 GÉNÉRATION DES DONNÉES - HELMET CONSULTING")
    print(f"{Fore.MAGENTA}{'='*60}\n")
    
    try:
        # Connexion à la base de données
        print(f"{Fore.CYAN}🔌 Connexion à MySQL...")
        connection = mysql.connector.connect(**DB_CONFIG)
        cursor = connection.cursor()
        print(f"{Fore.GREEN}✅ Connecté à la base '{DB_CONFIG['database']}'\n")
        
        # Génération des données
        generer_consultants(cursor, nombre=20)
        generer_clients(cursor, nombre=30)
        
        # Récupérer les IDs réels depuis la base
        cursor.execute("SELECT id FROM consultants")
        consultant_ids = [row[0] for row in cursor.fetchall()]
        
        cursor.execute("SELECT id FROM clients")
        client_ids = [row[0] for row in cursor.fetchall()]
        
        generer_projets(cursor, client_ids, nombre=50)
        
        cursor.execute("SELECT id FROM projets")
        projet_ids = [row[0] for row in cursor.fetchall()]
        
        generer_affectations(cursor, consultant_ids, projet_ids, nombre=80)
        generer_factures(cursor, projet_ids, nombre=100)
        generer_tickets(cursor, client_ids, projet_ids, consultant_ids, nombre=150)
        
        # Commit des changements
        connection.commit()
        
        # Statistiques finales
        print(f"\n{Fore.MAGENTA}{'='*60}")
        print(f"{Fore.MAGENTA}📊 STATISTIQUES DES DONNÉES GÉNÉRÉES")
        print(f"{Fore.MAGENTA}{'='*60}")
        
        tables = ['consultants', 'clients', 'projets', 'affectations', 'factures', 'tickets_support']
        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            print(f"{Fore.GREEN}{table.capitalize():<20} : {count:>5} lignes")
        
        print(f"\n{Fore.GREEN}🎉 Génération terminée avec succès !")
        print(f"{Fore.CYAN}👉 Tu peux maintenant installer Metabase et créer tes dashboards.")
        print(f"{Fore.MAGENTA}{'='*60}\n")
        
    except mysql.connector.Error as e:
        print(f"\n{Fore.RED}❌ Erreur MySQL: {e}")
        sys.exit(1)
        
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

if __name__ == "__main__":
    main()