import sqlite3
import logging
import psutil
import datetime
import os
from werkzeug.exceptions import abort
import sqlite3

#Database
CONNEXION = sqlite3.connect('booth.db')
#Globals
ID_BOOTH = 0

def closeConnexion():
    CONNEXION.close()
    logging.info("Connexion à la base de données fermée.")


def initBDD(CONFIG, ID):#nous pemert d'appeler la fonction crée table de deux manière différente
    #1er manière est d'appeler la fonction cree table de cette manière creeTable(connexion)
    #2ème est de l'appeler mais avec des données à inserer dans la base de données
    cursor = CONNEXION.cursor()

    try:

        ligneTable = check_if_table_exist(CONNEXION,'PHOTOMATON')
        if not ligneTable:
            # Création des tables
            cursor.execute("""
                PRAGMA foreign_keys = ON
            """
            )

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS PHOTOMATON(
                ID INTEGER PRIMARY KEY AUTOINCREMENT,
                Nom VARCHAR(20),
                FormatDefaut VARCHAR(10),
                TPECP INT,
                bPRINT BOOL DEFAULT 1,
                bLEDSTRIP BOOL DEFAULT 0,
                bROTATE_MATRIX BOOL DEFAULT 0,
                bANALOG_READ BOOL DEFAULT 0
            );
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS CONFIGURATION(
                ID INTEGER PRIMARY KEY AUTOINCREMENT,
                           // TODO: Ajouter nom design varchar 255
                bDefault BOOL DEFAULT 0,
                Prix INT,
                Bkpimg BOOL,
                BkpPath BOOL,
                dtDebut DATETIME DEFAULT CURRENT_TIMESTAMP,
                dtFin DATETIME DEFAULT CURRENT_TIMESTAMP,
                nbPOSES INT,
                ID_PHOTOMATON INT,
                IA BOOL DEFAULT 0,
                bChoixDesign BOOL DEFAULT 0,
                FOREIGN KEY (ID_PHOTOMATON) REFERENCES PHOTOMATON(ID)
            );
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS DESIGN(
                ID INTEGER PRIMARY KEY AUTOINCREMENT,
                           //TODO: Ajouter nom du design varchar 255
                NomDesign VARCHAR(255)?
                Format VARCHAR(10),
                Background VARCHAR(10),
                ID_CONFIG INT,
                FOREIGN KEY (ID_CONFIG) REFERENCES CONFIGURATION(ID)
            );
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS PHOTO(
                ID INTEGER PRIMARY KEY AUTOINCREMENT,
                ID_PHOTOMATON INT,
                Date DATETIME DEFAULT CURRENT_TIMESTAMP,
                ModePaiement VARCHAR(10),
                Repertoire VARCHAR(10),
                ID_DESIGN INT,
                FOREIGN KEY (ID_DESIGN) REFERENCES DESIGN(ID),
                FOREIGN KEY (ID_PHOTOMATON) REFERENCES PHOTOMATON(ID)
            );
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS LAYER(
                ID INTEGER PRIMARY KEY AUTOINCREMENT,
                ImagePath VARCHAR(50),
                PosX INT,
                PosY INT,
                ID_DESIGN INTEGER,
                FOREIGN KEY (ID_DESIGN) REFERENCES DESIGN(ID)
            );
            """)
            CONNEXION.commit()
            logging.info("Les tables ont été créées avec succès.")
    except sqlite3.Error as e:
        logging.error(f"Les tables n'ont pas pu être créées : {e}")

def insertIntoTable(table,values):
    cursor = CONNEXION.cursor()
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
                "INSERT INTO LAYER (ImagePath, PosX, PosY, IdConf) VALUES (?, ?, ?, ?, ?)",
                values
            )
        elif table == "TYPECONF":
            cursor.execute(
                "INSERT INTO TYPECONF (IdphotoM, IdConf) VALUES (?, ?)",
                values
            )
        else:
            raise ValueError(f"Table '{table}' non reconnue.")
        CONNEXION.commit()
 
        logging.info(f"Données insérées avec succès dans la table {table}.")
    except sqlite3.Error as e:
            logging.error(f"Erreur d'insertion dans la table {table} : {e}")

def loadConfig(CONFIG, NOM_BOOTH):
    global ID_BOOTH
    cursor = CONNEXION.cursor()
    cursor.execute("SELECT * FROM PHOTOMATON")
    
    #si aucune donnnée on va créer les infos dans la bdd.
    row = cursor.fetchone()
    if row is None:
        ID_BOOTH = initConfig(CONFIG, NOM_BOOTH)
        cursor.execute("SELECT * FROM PHOTOMATON")
        row = cursor.fetchone()
    
    ID_BOOTH = row[0] 
    bPrint = row[4] 
    tpecp = row[3] 
    bLedStrip = row[5]
    bRotateMatrix = row[6]
    bAnalogRead = row[7]

    #chargement des données de config par défaut depuis la bdd
    cursor.execute("SELECT ID_CONFIG, Prix, DESIGN.format, Bkpimg, BkpPath, DESIGN.Background, nbPOSES, IA, LAYER.ID, ImagePath, PosX, PosY " \
    "FROM CONFIGURATION, DESIGN, LAYER " \
    "WHERE CONFIGURATION.ID = DESIGN.ID_CONFIG " \
    "AND DESIGN.ID = LAYER.ID_DESIGN " \
    "AND ID_PHOTOMATON = ? AND CONFIGURATION.bDefault = 1", (ID_BOOTH,))
    row = cursor.fetchone()

    CONFIG["price"] = row[1]
    CONFIG["format"] = row[2]
    CONFIG["bkpimg"] = bool(row[3])
    CONFIG["bkp_path"] = row[4]
    CONFIG["background"] = row[5]
    CONFIG["photo_count"] = row[6]
    CONFIG["photo_pause"] = tpecp
    CONFIG["print"] = bool(bPrint)
    CONFIG["ledstrip"] = bool(bLedStrip)
    CONFIG["rotate_matrix"] = bool(bRotateMatrix)
    CONFIG["analog_read"] = bool(bAnalogRead)
    CONFIG["ia"] = bool(row[7])

    #chargement des layers associés aux configs
    for row in cursor:
        CONFIG["layers"][row[8]] = {
            "img": row[9],
            "x": row[10],
            "y": row[11],
            "format": row[2]
        }

    return CONFIG

def initConfig(CONFIG, NOM_BOOTH):
    logging.info("Création config par défaut issue du fichier json sur la machine")
    cursor = CONNEXION.cursor()
    cursor.execute(
        "INSERT INTO PHOTOMATON (Nom, FormatDefaut, TPECP, bPRINT, bLEDSTRIP, bROTATE_MATRIX, bANALOG_READ) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (NOM_BOOTH, CONFIG["format"], CONFIG["photo_count"], CONFIG["print"], CONFIG["ledstrip"], CONFIG["analog_read"], CONFIG["rotate_matrix"])
    )
    IDBOOTH = cursor.lastrowid

    layers = CONFIG["layers"]
    for layer in layers.values():
        format = layer["format"]

        #check si on a déja créé cette config.
        cursor.execute("SELECT * FROM CONFIGURATION")
        row = cursor.fetchone()
        if row is None:
            cursor.execute("INSERT INTO CONFIGURATION (bDefault, Prix, Bkpimg, BkpPath, nbPOSES, IA, ID_PHOTOMATON, bChoixDesign) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (1, CONFIG["price"], CONFIG["bkpimg"], CONFIG["bkp_path"], CONFIG["photo_count"], CONFIG["ia"], IDBOOTH, CONFIG["bChoixDesign"]))
            IDCONFIG = cursor.lastrowid
        else:
            IDCONFIG = row[0]

        #check si on a déja créé ce design.        
        cursor.execute("SELECT * FROM DESIGN WHERE ID_CONFIG = ? AND Format = ?", (IDCONFIG, format))
        row = cursor.fetchone()
        if row is None:
            #création design
            cursor.execute("INSERT INTO DESIGN (Format, Background, ID_CONFIG) VALUES (?, ?, ?)",
                    (format, "background.jpg", IDCONFIG))
            IDDESIGN = cursor.lastrowid
        else:
            IDDESIGN = row[0]

        #création des layers associés à ce design
        cursor.execute("INSERT INTO LAYER (ImagePath, PosX, PosY, ID_DESIGN) VALUES (?, ?, ?, ?)",
                (layer["img"], layer["x"], layer["y"], IDDESIGN))

    CONNEXION.commit()


def refreshConfig(CONFIG):
    global ID_BOOTH
    cursor = CONNEXION.cursor()
    cursor.execute("SELECT * FROM PHOTOMATON")
    
    #si aucune donnnée on va créer les infos dans la bdd.
    row = cursor.fetchone()
    ID_BOOTH = row[0] 
    bPrint = row[4] 
    tpecp = row[3] 
    bLedStrip = row[5]
    bRotateMatrix = row[6]
    bAnalogRead = row[7]

    #chargement des données de config par défaut depuis la bdd
    cursor.execute("SELECT ID_CONFIG, Prix, Bkpimg, BkpPath, nbPOSES, IA, DtDebut, DtFin, bDefault " \
    "FROM CONFIGURATION, DESIGN, LAYER " \
    "WHERE CONFIGURATION.ID = DESIGN.ID_CONFIG " \
    "AND DESIGN.ID = LAYER.ID_DESIGN " \
    "AND ID_PHOTOMATON = ?", (ID_BOOTH,))

    activeRow = None
    currentDate = datetime.datetime.now()
    for row in cursor:
        if row[8] == 1:  # Vérifie si c'est la config par défaut
            activeRow = row
            break
        else:
            dtDebut = datetime.datetime.strptime(row[6], "%Y-%m-%d %H:%M:%S")
            dtFin = datetime.datetime.strptime(row[7], "%Y-%m-%d %H:%M:%S")

            if dtDebut <= currentDate <= dtFin:
                # Config active trouvée !
                activeRow = row
                break  # Prend la première config active trouvée

    row = cursor.fetchone()
    IDCONF = activeRow[0]
    CONFIG["price"] = activeRow[1]
    CONFIG["bkpimg"] = bool(activeRow[2])
    CONFIG["bkp_path"] = activeRow[3]
    CONFIG["photo_count"] = activeRow[4]
    CONFIG["photo_pause"] = tpecp
    CONFIG["print"] = bool(bPrint)
    CONFIG["ledstrip"] = bool(bLedStrip)
    CONFIG["rotate_matrix"] = bool(bRotateMatrix)
    CONFIG["analog_read"] = bool(bAnalogRead)
    CONFIG["ia"] = bool(activeRow[5])

    #chargement des designs et layers correspondants à la config active
    cursor.execute("SELECT DESIGN.ID, DESIGN.Format, DESIGN.Background, LAYER.ID, LAYER.ImagePath, LAYER.PosX, LAYER.PosY " \
                   "FROM DESIGN, LAYER " \
                   "WHERE DESIGN.ID = LAYER.ID_DESIGN AND DESIGN.ID_CONFIG = ? ", (IDCONF,))

    row = cursor.fetchone()
    IDDESIGN = row[0]
    format = row[1]
    CONFIG["background"] = row[2]
    CONFIG["format"] = row[1]

    #chargement des layers associés aux configs
    for row in cursor:
        CONFIG["layers"][row[3]] = {
            "img": row[4],
            "x": row[5],
            "y": row[6],
            "format": format
        }

    return IDDESIGN
def insertPhoto(IDDESIGN, values):
    global ID_BOOTH
    cursor = CONNEXION.cursor()
    try:
        cursor.execute("INSERT INTO PHOTO (ID_PHOTOMATON, ID_DESIGN, ModePaiement, Repertoire) VALUES (?, ?, ?, ?)", (ID_BOOTH, IDDESIGN, *values))
        CONNEXION.commit()
    except sqlite3.Error as e:
        logging.error(f"Erreur insert photo : {e}")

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

#recupération de la directory absolue de la base
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

#récupération du chemin du dossier qui contiens les dossiers qui contiens les photos
BASE_CAPTURE_FOLDER = os.path.abspath(
    os.path.join(os.path.dirname(__file__), '.', 'base', 'captures')
)

#connection a la base données
def get_db_connection():
	conn = sqlite3.connect('booth.db')
	conn.row_factory = sqlite3.Row
	return conn

#fonction qui va permettre a la recupération des données en fonction de la parametre
def get_photoId(photo_id):
	conn = get_db_connection()
	Id = conn.execute("SELECT * FROM PHOTO WHERE IdPhoto = ?", (photo_id,)).fetchone()
	conn.close()
	if Id is None:
		abort(404)
	return Id

#fonction qui va recuperer le chemin insérer dans la base données afin qu'on puisse accéder aux photos
def get_folder_name_from_db(photo_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT Repertoire FROM PHOTO WHERE ID = ?', (photo_id,))
    result = cursor.fetchone()
    conn.close()
    if result:
        return result['Repertoire']
    return None

def get_full_folder_from_db(photo_id):
    folder_name = get_folder_name_from_db(photo_id)

    if not folder_name:
        return None

    full_path = os.path.join(BASE_CAPTURE_FOLDER, folder_name)
    return full_path

def description_photo(photoId):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        photo = cursor.execute("SELECT * FROM PHOTO where ID = ?",(photoId,)).fetchall()
        conn.commit()
        return photo
    except Exception as e:
        conn.rollback()
        print(f"Il y'a eu une erreur : {e}")
    finally:
        conn.close()

def all_photo():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        photo = cursor.execute("SELECT * FROM PHOTO ORDER BY Date").fetchall()
        return photo
    except Exception as e:
        conn.rollback()
        print(f"Il y'a eu une erreur : {e}")
    finally:
        conn.close()

def all_photomaton():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        photomaton = cursor.execute("SELECT * FROM PHOTOMATON").fetchall()
        return photomaton
    except Exception as e:
        conn.rollback()
        print(f"Il ya eu une erreur: {e}")
    finally:
        conn.close()

def all_configuration():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        configuration = cursor.execute("SELECT * FROM CONFIGURATION").fetchall()
        return configuration
    except Exception as e:
        conn.rollback()
        print(f"Il ya eu une erreur: {e}")
    finally:
        conn.close()

def get_all_configuration_from_id(configuration_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        config = cursor.execute("SELECT * FROM CONFIGURATION WHERE ID = ?", (configuration_id,)).fetchone()
        conn.commit()
        return config
    except Exception as e:
        conn.rollback()
        print(f"Il ya eu une erreur: {e}")
    finally:
        conn.close()

def update(a, b, c, d, e, f, g, h, i, ID):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            UPDATE CONFIGURATION
            SET bDefault = ?, Bkpimg = ?, BkpPath = ?, dtDebut = ?, dtFin = ?,
                nbPOSES = ?, IA = ?, bChoixDesign = ?, NomConfig = ?
            WHERE ID = ?;
        """, (a, b, c, d, e, f, g, h, i, ID))
        conn.commit()
    except Exception as e:
        conn.rollback()
        print(f"There was an error: {e}")
    finally:
        conn.close()

def Insert(a, b, c, d, e, f,g):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO CONFIGURATION (bDefault,Bkpimg,BkpPath,nbPOSES,IA,bChoixDesign,NomConfig)
            VALUES (?,?,?,?,?,?,?);
        """, (a, b, c, d, e, f,g,))
        conn.commit()
    except Exception as e:
        conn.rollback()
        print(f"There was an error: {e}")
    finally:
        conn.close()

def Delete(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM CONFIGURATION WHERE ID = ?", (id,))
        conn.commit()
    except Exception as e:
        conn.rollback()
        print(f"There was an error: {e}")
    finally:
        conn.close()

def detail_photo(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT PHOTO.ID AS photo_id, *
            FROM DESIGN 
            JOIN PHOTO ON DESIGN.ID = PHOTO.ID_DESIGN 
            JOIN CONFIGURATION ON CONFIGURATION.ID = DESIGN.ID_CONFIG
            WHERE PHOTO.ID = ?;
        """, (id,))
        return cursor.fetchone()

    except Exception as e:
        print(f"There was an error: {e}")
    finally:
        conn.close()
def get_nom():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT Nom FROM PHOTOMATON")
        row = cursor.fetchone()
        return row[0]
    except Exception as e:
        print(f"There was an error: {e}")
    finally:
        conn.close()

def get_format(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT Format FROM DESIGN WHERE ID = ?", (id,))
        row = cursor.fetchone()
        return row[0]

    except Exception as e:
        print(f"There was an error: {e}")
    finally:
        conn.close()

def get_design_linked_with_config(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        linked = cursor.execute("SELECT * FROM DESIGN WHERE ID_CONFIG = ?", (id,)).fetchall()
        return linked
    except Exception as e:
        print(f"There was an error: {e}")
    finally:
        conn.close()
        
def update_bdefault(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            UPDATE CONFIGURATION
            SET bDefault = CASE
                WHEN ID = ? THEN 1
                ELSE 0
            END;
        """, (id,))
        conn.commit()
    except Exception as e:
        print(f"There was an error: {e}")
    finally:
        conn.close()


def insert_config(data):
    """
    Inserts a new configuration and returns the inserted row ID.
    """
    conn = get_db_connection()
    c = conn.cursor()
    
    query = """
        INSERT INTO CONFIGURATION (bDefault, Bkpimg, BkpPath, nbPOSES, IA, bChoixDesign, NomConfig)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """
    values = (
        0,  # Temporary value for bDefault
        data['Bkpimg'],
        data['BkpPath'],
        data['nbPOSES'],
        data['IA'],
        data['bChoixDesign'],
        data['NomConfig']
    )

    c.execute(query, values)
    new_id = c.lastrowid
    conn.commit()
    conn.close()
    return new_id


def reset_all_bdefault_except(config_id):
    """
    Sets bDefault = 0 for all rows except the given config_id.
    """
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("UPDATE CONFIGURATION SET bDefault = 0 WHERE ID != ?", (config_id,))
    conn.commit()
    conn.close()


def set_bdefault_only_for(config_id):
    """
    Resets all others, sets bDefault = 1 only for the given config_id.
    """
    reset_all_bdefault_except(config_id)

    conn = get_db_connection()
    c = conn.cursor()
    c.execute("UPDATE CONFIGURATION SET bDefault = 1 WHERE ID = ?", (config_id,))
    conn.commit()
    conn.close()

def get_layers(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM LAYER WHERE ID_DESIGN = ?", (id,))
        return cursor.fetchall()
    except Exception as e:
        print(f"There was an error: {e}")
    finally:
        conn.close()

def update_layer(imgP,posX,posY,iddesign,id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""UPDATE LAYER
                       SET ImagePath = ?, PosX = ?, PosY = ?, ID_DESIGN = ?
                       WHERE ID = ?""", (imgP,posX,posY,iddesign,id,))
        conn.commit()
    except Exception as e:
        conn.rollback()
        print(f"Il y a eu une erreur: {e}")
    finally:
        conn.close()