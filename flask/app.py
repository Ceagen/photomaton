from flask import Flask,render_template,url_for,redirect,send_file,request,redirect
import os
import sqlite3
from werkzeug.exceptions import abort
import subprocess
import platform
from library import *
import sys
import argparse
import json
from pathlib import Path

base_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'base'))
sys.path.append(base_path)

#import des fichiers telque printerinfo pour les info de l'imprimante
import printerInfos

#config json
config_path = Path(base_path, "config.json")
with open(config_path, "r") as f:
    CONFIG = json.load(f)

BKPPATH  = CONFIG['bkp_path']

app = Flask(__name__)

@app.route('/')
def index():
    photomaton = all_photomaton()
    photo = all_photo()
    config = all_configuration()
    return render_template('index.html', photo=photo, photomaton = photomaton, config = config)

@app.route('/photo/<int:photo_id>')
def photo(photo_id):
    folder_path = get_full_folder_from_db(photo_id)

    if not folder_path or not os.path.exists(folder_path):
        return "Photo folder not found", 404

    # List only image files
    image_filenames = [
        f for f in os.listdir(folder_path)
        if f.lower().endswith(('.jpg', '.jpeg', '.png', '.gif'))
    ]

    details = detail_photo(photo_id)

    return render_template('photo.html', photo_id=photo_id, images=image_filenames, details = details)

@app.route('/media/<int:photo_id>/<filename>')
def serve_image(photo_id, filename):
    folder_path = get_full_folder_from_db(photo_id)

    if not folder_path:
        return "Folder not found", 404

    full_path = os.path.join(folder_path, filename)

    # Basic security check to prevent path traversal
    if ".." in filename or filename.startswith("/"):
        return "Invalid filename", 400

    if os.path.exists(full_path):
        return send_file(full_path)
    else:
        return "Image not found", 404

@app.route('/print/<int:photo_id>/<filename>', methods = ['GET','POST'])
def print_image(photo_id, filename):
    folder_path = get_full_folder_from_db(photo_id)
    if not folder_path:
        return "Folder not found", 404

    full_path = os.path.join(folder_path, filename)
    if not os.path.exists(full_path):
        return "Image not found", 404

    try:
        if platform.system() == "Windows":
            os.startfile(full_path, "print")
        elif platform.system() in ["Linux", "Darwin"]:
            subprocess.run(["lp", full_path])
        else:
            return "Unsupported OS", 500

        #return f"Sent {filename} to printer."
        print(f"[DEBUG] Would print file: {full_path}")
    except Exception as e:
        return f"Failed to print: {str(e)}", 500
    
@app.route('/photo/modif_details/<int:photo_id>', methods=['GET','POST'])
def modif_details(photo_id):
    if request.method == 'POST':
        update_details(
            request.form['Format'],
            request.form['Background'],
            request.form['Nom'],
            request.form['bDefault'],
            request.form['Prix'],
            request.form['Bkpimg'],
            request.form['nbPOSES'],
            request.form['IA'],
            request.form['bChoixDesign'],
            request.form['Date'],
            request.form['ModePaiement'],
            request.form['Repertoire'],
            photo_id
        )
        return redirect(url_for('photo', photo_id=photo_id))
    
    details = detail_photo(photo_id)
    return render_template('edit_details.html', details = details)
    
@app.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        Insert(
            request.form['bDefault'],
            request.form['Bkpimg'],
            request.form['BkpPath'],
            request.form['nbPOSES'],
            request.form['IA'],
            request.form['bChoixDesign']
        )
        return redirect(url_for('index'))
    return render_template('create.html')

@app.route('/<int:config_id>/edit_configuration', methods=['GET', 'POST'])
def edit_configuration(config_id):
    if request.method == 'POST':
        update(
            request.form['bDefault'],
            request.form['Bkpimg'],
            request.form['BkpPath'],
            request.form['dtDebut'],
            request.form['dtFin'],
            request.form['nbPOSES'],
            request.form['IA'],
            request.form['bChoixDesign'],
            config_id
        )
        return redirect(url_for('index'))

    config = get_all_configuration_from_id(config_id)
    return render_template('edit_configuration.html', config=config)

@app.route('/<int:config_id>/delete')
def delete(config_id):
    Delete(config_id)
    return redirect(url_for('index'))

if __name__ == "__main__":
    app.run(debug=True)