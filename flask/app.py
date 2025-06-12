from flask import Flask,render_template,url_for,redirect,send_file
import os
import sqlite3
from werkzeug.exceptions import abort

app = Flask(__name__)

#recupération de la directory absolue de la base
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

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
def get_capture_folder_from_db(photo_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT Repertoire FROM PHOTO WHERE ID = ?', (photo_id,))
    result = cursor.fetchone()
    conn.close()
    if result:
        return result['Repertoire']
    return None

@app.route('/')
def index():
    conn = get_db_connection()
    photomaton = conn.execute('SELECT * FROM PHOTOMATON').fetchall()
    photo = conn.execute('SELECT * FROM PHOTO').fetchall()
    config = conn.execute('SELECT * FROM CONFIGURATION').fetchall()
    conn.close()
    return render_template('index.html', photo=photo, photomaton = photomaton, config = config)

@app.route('/photo/<int:photo_id>')
def photo(photo_id):
    folder_path = get_capture_folder_from_db(photo_id)
    
    if not folder_path or not os.path.exists(folder_path):
        return "Photo folder not found", 404

    # Avoir que les des fichiers image
    image_filenames = [
        f for f in os.listdir(folder_path)
        if f.lower().endswith(('.jpg', '.jpeg', '.png', '.gif'))
    ]

    return render_template('photo.html', photo_id=photo_id, images=image_filenames)

@app.route('/media/<int:photo_id>/<filename>')
def serve_image(photo_id, filename):
    folder_path = get_capture_folder_from_db(photo_id)

    if not folder_path:
        return "Folder not found", 404

    full_path = os.path.join(folder_path, filename)

    if os.path.exists(full_path):
        return send_file(full_path)
    else:
        return "Image not found", 404

if __name__ == "__main__":
    app.run(debug=True)