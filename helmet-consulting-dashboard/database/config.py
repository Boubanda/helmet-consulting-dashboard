"""
Configuration de la connexion MySQL pour le projet Helmet Consulting
"""

# Configuration de la base de données
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'helmet2025',  # ✅ Mot de passe MySQL configuré
    'database': 'helmet_consulting',
    'raise_on_warnings': True
}

# Configuration alternative si tu utilises un autre utilisateur
# DB_CONFIG = {
#     'host': 'localhost',
#     'user': 'helmet_user',
#     'password': 'helmet_password',
#     'database': 'helmet_consulting',
#     'raise_on_warnings': True
# }

def get_db_config():
    """
    Retourne la configuration de la base de données
    """
    return DB_CONFIG

def print_config_info():
    """
    Affiche les informations de configuration (sans le mot de passe)
    """
    print("=" * 50)
    print("Configuration MySQL")
    print("=" * 50)
    print(f"Host: {DB_CONFIG['host']}")
    print(f"User: {DB_CONFIG['user']}")
    print(f"Database: {DB_CONFIG['database']}")
    print(f"Password: {'*' * len(DB_CONFIG['password'])}")
    print("=" * 50)