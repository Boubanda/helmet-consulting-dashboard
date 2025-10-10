"""
Script de test de connexion à MySQL
Vérifie que la configuration est correcte avant de créer la base de données
"""

import sys
import os
from pathlib import Path

# Ajouter le dossier parent au path pour importer config
sys.path.append(str(Path(__file__).parent.parent))

try:
    import mysql.connector
    from database.config import DB_CONFIG, print_config_info
    from colorama import Fore, Style, init
    init(autoreset=True)
except ImportError as e:
    print("❌ Erreur d'importation:", e)
    print("Assure-toi d'avoir installé les dépendances avec: pip install -r requirements.txt")
    sys.exit(1)

def test_mysql_service():
    """
    Teste si le service MySQL est actif
    """
    print(f"\n{Fore.CYAN}{'='*60}")
    print(f"{Fore.CYAN}TEST 1 : Vérification du service MySQL")
    print(f"{Fore.CYAN}{'='*60}")
    
    try:
        # Connexion sans spécifier de base de données
        connection = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password']
        )
        
        if connection.is_connected():
            db_info = connection.get_server_info()
            print(f"{Fore.GREEN}✅ MySQL est actif")
            print(f"{Fore.GREEN}   Version du serveur: {db_info}")
            connection.close()
            return True
            
    except mysql.connector.Error as e:
        print(f"{Fore.RED}❌ Erreur de connexion MySQL:")
        print(f"{Fore.RED}   {e}")
        print(f"\n{Fore.YELLOW}💡 Solutions possibles:")
        print(f"{Fore.YELLOW}   1. Vérifie que MySQL est démarré: brew services start mysql")
        print(f"{Fore.YELLOW}   2. Vérifie ton mot de passe dans database/config.py")
        print(f"{Fore.YELLOW}   3. Vérifie que l'utilisateur 'root' existe")
        return False

def test_database_exists():
    """
    Vérifie si la base de données helmet_consulting existe
    """
    print(f"\n{Fore.CYAN}{'='*60}")
    print(f"{Fore.CYAN}TEST 2 : Vérification de la base de données")
    print(f"{Fore.CYAN}{'='*60}")
    
    try:
        connection = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password']
        )
        
        cursor = connection.cursor()
        cursor.execute("SHOW DATABASES LIKE 'helmet_consulting'")
        result = cursor.fetchone()
        
        if result:
            print(f"{Fore.GREEN}✅ La base de données 'helmet_consulting' existe")
            
            # Affiche les tables existantes
            cursor.execute("USE helmet_consulting")
            cursor.execute("SHOW TABLES")
            tables = cursor.fetchall()
            
            if tables:
                print(f"{Fore.GREEN}   Tables trouvées:")
                for table in tables:
                    print(f"{Fore.GREEN}   - {table[0]}")
            else:
                print(f"{Fore.YELLOW}   ⚠️  La base existe mais aucune table n'est créée")
        else:
            print(f"{Fore.YELLOW}⚠️  La base de données 'helmet_consulting' n'existe pas encore")
            print(f"{Fore.YELLOW}   Lance le script setup_database.py pour la créer")
        
        cursor.close()
        connection.close()
        return bool(result)
        
    except mysql.connector.Error as e:
        print(f"{Fore.RED}❌ Erreur: {e}")
        return False

def test_full_connection():
    """
    Teste la connexion complète à la base de données
    """
    print(f"\n{Fore.CYAN}{'='*60}")
    print(f"{Fore.CYAN}TEST 3 : Connexion complète à la base de données")
    print(f"{Fore.CYAN}{'='*60}")
    
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        
        if connection.is_connected():
            print(f"{Fore.GREEN}✅ Connexion réussie à 'helmet_consulting'")
            
            cursor = connection.cursor()
            
            # Test d'une requête simple
            cursor.execute("SELECT DATABASE()")
            db_name = cursor.fetchone()
            print(f"{Fore.GREEN}   Base de données active: {db_name[0]}")
            
            cursor.close()
            connection.close()
            return True
            
    except mysql.connector.Error as e:
        if "Unknown database" in str(e):
            print(f"{Fore.YELLOW}⚠️  La base de données n'existe pas encore")
            print(f"{Fore.YELLOW}   C'est normal si tu n'as pas encore lancé setup_database.py")
        else:
            print(f"{Fore.RED}❌ Erreur: {e}")
        return False

def main():
    """
    Fonction principale qui lance tous les tests
    """
    print(f"\n{Fore.MAGENTA}{'='*60}")
    print(f"{Fore.MAGENTA}🔍 TEST DE CONNEXION MYSQL - HELMET CONSULTING")
    print(f"{Fore.MAGENTA}{'='*60}")
    
    # Affiche la configuration
    print_config_info()
    
    # Lance les tests
    test1 = test_mysql_service()
    
    if test1:
        test2 = test_database_exists()
        test3 = test_full_connection()
        
        # Résumé final
        print(f"\n{Fore.MAGENTA}{'='*60}")
        print(f"{Fore.MAGENTA}📊 RÉSUMÉ DES TESTS")
        print(f"{Fore.MAGENTA}{'='*60}")
        print(f"{'Service MySQL:':<30} {Fore.GREEN}✅ OK{Style.RESET_ALL}" if test1 else f"{'Service MySQL:':<30} {Fore.RED}❌ ERREUR{Style.RESET_ALL}")
        print(f"{'Base de données:':<30} {Fore.GREEN}✅ OK{Style.RESET_ALL}" if test2 else f"{'Base de données:':<30} {Fore.YELLOW}⚠️  À CRÉER{Style.RESET_ALL}")
        print(f"{'Connexion complète:':<30} {Fore.GREEN}✅ OK{Style.RESET_ALL}" if test3 else f"{'Connexion complète:':<30} {Fore.YELLOW}⚠️  À CRÉER{Style.RESET_ALL}")
        
        if test1 and test2 and test3:
            print(f"\n{Fore.GREEN}🎉 Tout fonctionne parfaitement !")
            print(f"{Fore.GREEN}   Tu peux maintenant créer tes dashboards Metabase.")
        elif test1 and not test2:
            print(f"\n{Fore.YELLOW}📝 Prochaine étape:")
            print(f"{Fore.YELLOW}   Lance: python scripts/setup_database.py")
        
    else:
        print(f"\n{Fore.RED}❌ Le service MySQL n'est pas accessible.")
        print(f"{Fore.RED}   Corrige ce problème avant de continuer.")
    
    print(f"\n{Fore.MAGENTA}{'='*60}\n")

if __name__ == "__main__":
    main()