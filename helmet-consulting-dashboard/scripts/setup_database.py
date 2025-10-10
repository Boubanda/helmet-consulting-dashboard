"""
Script d'installation automatique de la base de données Helmet Consulting
Crée la structure et génère les données en une seule commande
"""

import sys
import os
import time
from pathlib import Path

# Ajouter le dossier parent au path
sys.path.append(str(Path(__file__).parent.parent))

try:
    import mysql.connector
    from colorama import Fore, Style, init
    from database.config import DB_CONFIG, print_config_info
    init(autoreset=True)
except ImportError as e:
    print("❌ Erreur d'importation:", e)
    print("Installe: pip install -r requirements.txt")
    sys.exit(1)

def verifier_connexion_mysql():
    """Vérifie que MySQL est accessible"""
    print(f"\n{Fore.CYAN}🔍 Vérification de la connexion MySQL...")
    try:
        connection = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password']
        )
        connection.close()
        print(f"{Fore.GREEN}✅ MySQL est accessible")
        return True
    except mysql.connector.Error as e:
        print(f"{Fore.RED}❌ Impossible de se connecter à MySQL")
        print(f"{Fore.RED}   Erreur: {e}")
        print(f"\n{Fore.YELLOW}Solutions:")
        print(f"{Fore.YELLOW}   - Vérifie que MySQL est démarré: brew services start mysql")
        print(f"{Fore.YELLOW}   - Vérifie ton mot de passe dans database/config.py")
        return False

def creer_base_donnees():
    """Crée la base de données si elle n'existe pas"""
    print(f"\n{Fore.CYAN}🗄️  Création de la base de données...")
    
    try:
        connection = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password']
        )
        cursor = connection.cursor()
        
        # Vérifier si la base existe
        cursor.execute("SHOW DATABASES LIKE 'helmet_consulting'")
        exists = cursor.fetchone()
        
        if exists:
            print(f"{Fore.YELLOW}⚠️  La base 'helmet_consulting' existe déjà")
            reponse = input(f"{Fore.YELLOW}   Veux-tu la supprimer et la recréer? (o/N): ")
            
            if reponse.lower() != 'o':
                print(f"{Fore.CYAN}   Conservation de la base existante")
                cursor.close()
                connection.close()
                return True
            
            print(f"{Fore.CYAN}   Suppression de l'ancienne base...")
            cursor.execute("DROP DATABASE helmet_consulting")
        
        print(f"{Fore.CYAN}   Création de la nouvelle base...")
        cursor.execute("CREATE DATABASE helmet_consulting CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        print(f"{Fore.GREEN}✅ Base de données créée")
        
        cursor.close()
        connection.close()
        return True
        
    except mysql.connector.Error as e:
        print(f"{Fore.RED}❌ Erreur lors de la création: {e}")
        return False

def executer_schema_sql():
    """Execute le fichier schema.sql pour créer les tables"""
    print(f"\n{Fore.CYAN}📊 Création des tables...")
    
    # Chemin vers schema.sql
    schema_path = Path(__file__).parent.parent / "database" / "schema.sql"
    
    if not schema_path.exists():
        print(f"{Fore.RED}❌ Fichier schema.sql introuvable: {schema_path}")
        return False
    
    try:
        # Lire le fichier SQL
        with open(schema_path, 'r', encoding='utf-8') as f:
            sql_content = f.read()
        
        # Se connecter et exécuter
        connection = mysql.connector.connect(**DB_CONFIG)
        cursor = connection.cursor()
        
        # Découper et exécuter chaque commande
        commands = sql_content.split(';')
        
        for command in commands:
            command = command.strip()
            if command and not command.startswith('--'):
                try:
                    cursor.execute(command)
                except mysql.connector.Error as e:
                    # Ignorer les erreurs "table already exists"
                    if "already exists" not in str(e):
                        print(f"{Fore.YELLOW}⚠️  Warning: {e}")
        
        connection.commit()
        
        # Vérifier les tables créées
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        
        print(f"{Fore.GREEN}✅ {len(tables)} tables créées:")
        for table in tables:
            print(f"{Fore.GREEN}   - {table[0]}")
        
        cursor.close()
        connection.close()
        return True
        
    except Exception as e:
        print(f"{Fore.RED}❌ Erreur lors de l'exécution du schema: {e}")
        return False

def generer_donnees():
    """Lance le script de génération de données"""
    print(f"\n{Fore.CYAN}🎲 Génération des données fictives...")
    print(f"{Fore.CYAN}   (Cela peut prendre 30 secondes...)\n")
    
    try:
        # Importer et lancer seed_data
        from database.seed_data import main as seed_main
        seed_main()
        return True
        
    except Exception as e:
        print(f"{Fore.RED}❌ Erreur lors de la génération: {e}")
        return False

def afficher_resume():
    """Affiche un résumé et les prochaines étapes"""
    print(f"\n{Fore.MAGENTA}{'='*60}")
    print(f"{Fore.MAGENTA}🎉 INSTALLATION TERMINÉE AVEC SUCCÈS !")
    print(f"{Fore.MAGENTA}{'='*60}\n")
    
    print(f"{Fore.GREEN}✅ Base de données créée")
    print(f"{Fore.GREEN}✅ Tables et vues créées")
    print(f"{Fore.GREEN}✅ Données générées\n")
    
    print(f"{Fore.CYAN}📝 PROCHAINES ÉTAPES:\n")
    print(f"{Fore.YELLOW}1. Installer Metabase:")
    print(f"{Fore.WHITE}   brew install --cask metabase")
    print(f"{Fore.WHITE}   OU télécharge le JAR sur metabase.com\n")
    
    print(f"{Fore.YELLOW}2. Lancer Metabase:")
    print(f"{Fore.WHITE}   java -jar metabase.jar\n")
    
    print(f"{Fore.YELLOW}3. Configurer la connexion dans Metabase:")
    print(f"{Fore.WHITE}   - Type: MySQL")
    print(f"{Fore.WHITE}   - Host: localhost")
    print(f"{Fore.WHITE}   - Port: 3306")
    print(f"{Fore.WHITE}   - Database: helmet_consulting")
    print(f"{Fore.WHITE}   - User: {DB_CONFIG['user']}")
    print(f"{Fore.WHITE}   - Password: [ton mot de passe]\n")
    
    print(f"{Fore.YELLOW}4. Créer tes dashboards avec les vues SQL disponibles:")
    print(f"{Fore.WHITE}   - v_occupation_consultants")
    print(f"{Fore.WHITE}   - v_performance_commerciale")
    print(f"{Fore.WHITE}   - v_satisfaction_client")
    print(f"{Fore.WHITE}   - v_ca_mensuel\n")
    
    print(f"{Fore.MAGENTA}{'='*60}\n")

def main():
    """Fonction principale d'installation"""
    print(f"\n{Fore.MAGENTA}{'='*60}")
    print(f"{Fore.MAGENTA}🚀 INSTALLATION HELMET CONSULTING DATABASE")
    print(f"{Fore.MAGENTA}{'='*60}")
    
    # Afficher la config
    print_config_info()
    
    # Étapes d'installation
    etapes = [
        ("Vérification de MySQL", verifier_connexion_mysql),
        ("Création de la base", creer_base_donnees),
        ("Création des tables", executer_schema_sql),
        ("Génération des données", generer_donnees)
    ]
    
    for i, (nom, fonction) in enumerate(etapes, 1):
        print(f"\n{Fore.MAGENTA}{'='*60}")
        print(f"{Fore.MAGENTA}ÉTAPE {i}/{len(etapes)}: {nom}")
        print(f"{Fore.MAGENTA}{'='*60}")
        
        if not fonction():
            print(f"\n{Fore.RED}❌ Installation interrompue à l'étape: {nom}")
            sys.exit(1)
        
        time.sleep(1)  # Petite pause entre les étapes
    
    # Résumé final
    afficher_resume()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{Fore.YELLOW}⚠️  Installation annulée par l'utilisateur")
        sys.exit(0)
    except Exception as e:
        print(f"\n{Fore.RED}❌ Erreur inattendue: {e}")
        sys.exit(1)