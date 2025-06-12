from flask import Flask,render_template,url_for,redirect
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

@app.route('/')
def index():
	conn = get_db_connection()
	photomaton = conn.execute('SELECT * FROM PHOTOMATON').fetchall()
	photo = conn.execute('SELECT * FROM PHOTO').fetchall()
	conn.close
	return render_template('index.html', photo=photo, photomaton = photomaton)

@app.route('/photo/<int:photoId>')
def photo(photoId):
	Id = get_photoId(photoId)
	return render_template('photo.html', Id = Id)

if __name__ == "__main__":
	app.run(debug=True)