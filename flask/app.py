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
from printer import print_image

base_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'base'))
sys.path.append(base_path)

#import des fichiers telque printerinfo pour les info de l'imprimante
import printerInfos

name = get_nom()

app = Flask(__name__)

@app.route('/')
def index():
    photomaton = all_photomaton()
    photo = all_photo()
    config = all_configuration()

    return render_template('index.html', photo=photo, photomaton = photomaton, config = config, name = name)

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

    return render_template('photo.html', photo_id=photo_id, images=image_filenames, details = details, name = name)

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
def printer(photo_id, filename):
    repertoire = get_folder_name_from_db(photo_id)
    Format = get_format(photo_id)

    printer = print_image(repertoire,Format)
    if printer:
        return "Printing started", 200
    else:
        return "Printing failed", 500
    
@app.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        if request.form['checkBdefault'] == '1':
            Insert(
                0,
                request.form['Bkpimg'],
                request.form['BkpPath'],
                request.form['nbPOSES'],
                request.form['IA'],
                request.form['bChoixDesign'],
                request.form['NomConfig']
            )
            return redirect(url_for('index'))
    return render_template('create.html', name = name)

@app.route('/<int:config_id>/edit_configuration', methods=['GET', 'POST'])
def edit_configuration(config_id):
    if request.method == 'POST':
        update(
            request.form['checkBdefault'],
            request.form['Bkpimg'],
            request.form['BkpPath'],
            request.form['dtDebut'],
            request.form['dtFin'],
            request.form['nbPOSES'],
            request.form['IA'],
            request.form['bChoixDesign'],
            request.form['NomConfig'],
            config_id
        )
        if request.form['checkBdefault'] == '1':
            update_bdefault(config_id)
        return redirect(url_for('index'))

    config = get_all_configuration_from_id(config_id)
    design = get_design_linked_with_config(config_id)
    return render_template('edit_configuration.html', config=config, name = name, designs = design)

@app.route('/<int:config_id>/delete')
def delete(config_id):
    Delete(config_id)
    return redirect(url_for('index'))

if __name__ == "__main__":
    app.run(debug=True)