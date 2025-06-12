import sqlite3
import logging
import psutil

#Database
CONNEXION = sqlite3.connect('booth.db')

def initBDD(connexion, CONFIG, ID):#nous pemert d'appeler la fonction crée table de deux manière différente
    #1er manière est d'appeler la fonction cree table de cette manière creeTable(connexion)
    #2ème est de l'appeler mais avec des données à inserer dans la base de données
    cursor = connexion.cursor()

    try:

        ligneTable = check_if_table_exist(connexion,'PHOTOMATON')
        if not ligneTable:
            # Création des tables
            cursor.execute("""
                PRAGMA foreign_keys = ON
            """
            )
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS CONFIGURATION(
                IdConf INTEGER PRIMARY KEY AUTOINCREMENT,
                Prix INT,
                Format VARCHAR(10),
                Bkpimg BOOL,
                BkpPath BOOL,
                Background VARCHAR(10)
            );
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS PHOTO(
                IdPhoto INTEGER PRIMARY KEY AUTOINCREMENT,
                Nom VARCHAR(20),
                Date DATETIME DEFAULT CURRENT_TIMESTAMP,
                ModePaiement VARCHAR(10),
                Repertoire VARCHAR(10),
                IdConf INT,
                FOREIGN KEY (IdConf) REFERENCES CONFIGURATION(IdConf)
            );
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS PHOTOMATON(
                IdphotoM INT PRIMARY KEY,
                Nom VARCHAR(20),
                NbPhoto INT,
                FormatDefaut VARCHAR(10),
                TPECP INT,
                Print BOOL
            );
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS LAYER(
                IdLayer INTEGER PRIMARY KEY AUTOINCREMENT,
                Image VARCHAR(50),
                ImagePath VARCHAR(50),
                Format VARCHAR(10),
                PosX INT,
                PosY INT,
                IdConf INTERGER,
                FOREIGN KEY (IdConf) REFERENCES CONFIGURATION(IdConf)
            );
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS TYPECONF(
                IdphotoM VARCHAR(20),
                IdConf INTEGER,
                DateTemps_debut DATETIME DEFAULT CURRENT_TIMESTAMP,
                DateTemps_fin DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (IdphotoM) REFERENCES PHOTOMATON(IdphotoM),
                FOREIGN KEY (IdConf) REFERENCES CONFIGURATION(IdConf)
            );
            """)
            connexion.commit()

            insertIntoTable(CONNEXION,'CONFIGURATION',(CONFIG['price'],CONFIG['format'],CONFIG['bkpimg'],CONFIG['bkp_path'],'Background.jpg'))
            insertIntoTable(CONNEXION,'PHOTOMATON',(ID,CONFIG['format'], CONFIG['photo_count'],CONFIG['photo_pause'],CONFIG['print']))
       
            logging.info("Les tables ont été créées avec succès.")
    except sqlite3.Error as e:
        logging.error(f"Les tables n'ont pas pu être créées : {e}")

def insertIntoTable(connexion,table,values):
    cursor = connexion.cursor()
    try:
        if table == "PHOTO":
            cursor.execute(
                "INSERT INTO PHOTO (Nom, ModePaiement, Repertoire, IdConf) VALUES (?, ?, ?, ?)",
                values
            )
        elif table == "PHOTOMATON":
            cursor.execute(
                "INSERT INTO PHOTOMATON (Nom, FormatDefaut, NbPhoto, TPECP, Print) VALUES (?, ?, ?, ?, ?)",
                values
            )
        elif table == "CONFIGURATION":
            cursor.execute(
                "INSERT INTO CONFIGURATION (Prix, Format, Bkpimg, BkpPath, Background) VALUES (?, ?, ?, ?, ?)",
                values
            )
        elif table == "LAYER":
            cursor.execute(
                "INSERT INTO LAYER (Image, ImagePath, PosX, PosY, IdConf) VALUES (?, ?, ?, ?, ?)",
                values
            )
        elif table == "TYPECONF":
            cursor.execute(
                "INSERT INTO TYPECONF (IdphotoM, IdConf) VALUES (?, ?)",
                values
            )
        else:
            raise ValueError(f"Table '{table}' non reconnue.")
        connexion.commit()
 
        logging.info(f"Données insérées avec succès dans la table {table}.")
    except sqlite3.Error as e:
            logging.error(f"Erreur d'insertion dans la table {table} : {e}")

def is_script_running(script_name='mainCopy.py'): #fonction qui nous permet de verifier si le programme mainCopy est en train d'être executer
    for proc in psutil.process_iter(['pid','cmdline']):
        try:
            if any(script_name in arg for arg in proc.info['cmdline']):
                return True
        except (psutil.NoSuchProcess,psutil.AccessDenied):
            continue
    return False

def getIdphoto(Connexion):
    cursor = Connexion.cursor()
    cursor.execute("SELECT MAX(IdPhoto) FROM PHOTO")
    result = cursor.fetchone()[0]
    #next_id = (result[0] or 0) + 1 # handles NULL case
    return result

def getIdConf(connexion):
    cursor = connexion.cursor()
    cursor.execute("SELECT MAX(IdConf) FROM CONFIGURATION")
    result = cursor.fetchone()[0]
    return result

def getNom(connexion,Id):
    cursor = connexion.cursor()
    cursor.execute("SELECT Nom FROM PHOTOMATON WHERE Nom ='"+ Id+"'")
    result = cursor.fetchone()[0]
    return result
def getIdPhotoM(connexion):
    cursor = connexion.cursor()
    cursor.execute("SELECT MAX(IdphotoM) FROM PHOTOMATON")
    result = cursor.fetchone()[0]
    return result

def check_if_table_exist(connexion,table):
    cursor = connexion.cursor()

    # Query to check if the table exists
    cursor.execute("""
        SELECT name FROM sqlite_master 
        WHERE type='table' AND name=?;
    """, (table,))

    # Fetch result
    table_exists = cursor.fetchone()

    return table_exists

"""
def main():
    while True:
        if is_script_running():
            connexion = sqlite3.connect('booth.db')  #connexion la SGDB, BDD nommé (booth.db)

            if CB_inte
            
            connexion.close()  #fermeture de la connexion a la base de données.
    return 0  #permet de casser la boucle infinie de while True

if __name__ == "__main__":  #permet de faire marcher un code que quand c'est éxécuter, pas quand elle est importé.
    main()




    if GPIO.input(COIN_PIN) == GPIO.LOW: #verifie si le paiement à été fait par espèce et insere dans la base données espèce
"""