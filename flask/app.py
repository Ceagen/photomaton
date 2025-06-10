from flask import Flask,render_template,url_for,redirect
import sqlite3

app = Flask(__name__)

#connection a la base données
def get_db_connection():
	conn = sqlite3.connect('instance/booth.db')
	conn.row_factory = sqlite3.Row
	return conn

@app.route('/')
def index():
	conn = get_db_connection()
	photomaton = conn.execute("SELECT * FROM photomaton").fetchall()
	conn.close
	return render_template('index.html', photomaton=photomaton)

if __name__ == "__main__":
	app.run(debug=True)