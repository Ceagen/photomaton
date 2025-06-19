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

def update(a, b, c, d, e, f, g, h, ID):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            UPDATE CONFIGURATION
            SET bDefault = ?, Bkpimg = ?, BkpPath = ?, dtDebut = ?, dtFin = ?,
                nbPOSES = ?, IA = ?, bChoixDesign = ?
            WHERE ID = ?;
        """, (a, b, c, d, e, f, g, h, ID))
        conn.commit()
    except Exception as e:
        conn.rollback()
        print(f"There was an error: {e}")
    finally:
        conn.close()

def Insert(a, b, c, d, e, f):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO CONFIGURATION (bDefault,Bkpimg,BkpPath,nbPOSES,IA,bChoixDesign)
            VALUES (?,?,?,?,?,?);
        """, (a, b, c, d, e, f,))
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

def update_details(a,b,c,d,e,f,g,h,i,j,k,l,id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
    UPDATE CONFIGURATION
    SET Format = ?,
        Background = ?,
        Nom = ?,
        bDefault = ?,
        Prix = ?,
        Bkpimg = ?,
        nbPOSES = ?,
        IA = ?,
        bChoixDesign = ?,
        Date = ?,
        ModePaiement = ?,
        Repertoire = ?
    WHERE ID = (
        SELECT DESIGN.ID_CONFIG
        FROM PHOTO
        JOIN DESIGN ON DESIGN.ID = PHOTO.ID_DESIGN
        WHERE PHOTO.ID = ?
    );
""", (a,b,c,d,e,f,g,h,i,j,k,l,id))

    except Exception as z:
        conn.rollback()
        print(f"There was an error: {z}")
    finally:
        conn.close()

