import os
from werkzeug.exceptions import abort
import sqlite3

#recupération de la directory absolue de la base
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

#récupération du chemin du dossier qui contiens les dossiers qui contiens les photos
BASE_CAPTURE_FOLDER = os.path.abspath(
    os.path.join(os.path.dirname(__file__), '..', 'base', 'captures')
)

#acces a la directory de la base
db_path = os.path.join(BASE_DIR, '..', 'base', 'booth.db')

db_path = os.path.normpath(db_path)

#connection a la base données
def get_db_connection():
	conn = sqlite3.connect(db_path)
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