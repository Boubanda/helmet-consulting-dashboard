import mysql.connector

print("=" * 60)
print("REPARATION DE LA BASE DE DONNEES HELMET CONSULTING")
print("=" * 60)
password = input("\nEntre ton mot de passe MySQL root : ")

try:
    print("\nConnexion a MySQL...")
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password=password
    )
    
    cursor = conn.cursor()
    
    print("Creation de la base helmet_consulting...")
    cursor.execute("DROP DATABASE IF EXISTS helmet_consulting")
    cursor.execute("CREATE DATABASE helmet_consulting")
    cursor.execute("USE helmet_consulting")
    
    print("Lecture du fichier schema.sql...")
    with open('database/schema.sql', 'r', encoding='utf-8') as f:
        sql = f.read()
    
    print("Creation des tables...")
    for statement in sql.split(';'):
        if statement.strip() and not statement.strip().startswith('--'):
            try:
                cursor.execute(statement)
            except Exception:
                pass
    
    conn.commit()
    
    cursor.execute("SHOW TABLES")
    tables = cursor.fetchall()
    
    print(f"\nSucces : {len(tables)} tables creees :")
    for table in tables:
        print(f"   - {table[0]}")
    
    print("\nMise a jour de config.py...")
    with open('database/config.py', 'r') as f:
        content = f.read()
    
    new_pass = f"'password': '{password}'"
    content = content.replace("'password': 'helmet2025'", new_pass)
    
    with open('database/config.py', 'w') as f:
        f.write(content)
    
    print("config.py mis a jour")
    print("\n" + "=" * 60)
    print("REPARATION TERMINEE !")
    print("=" * 60)
    print("\nMaintenant lance : python3 scripts/setup_database.py")
    
    cursor.close()
    conn.close()
    
except mysql.connector.Error as e:
    print(f"\nErreur : {e}")
    print("\n1. MySQL pas demarre ? Va dans Preferences Systeme > MySQL")
    print("2. Mot de passe incorrect ? Reessaie")
except FileNotFoundError:
    print("\nFichier schema.sql introuvable")
