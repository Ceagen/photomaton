from flask import Flask,render_template,url_for,redirect,send_file,request,redirect,jsonify
import os
import sqlite3
from werkzeug.exceptions import abort
import subprocess
import platform
from library import *
import sys
from pathlib import Path
from printer import print_image

base_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'base'))
sys.path.append(base_path)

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
        form = request.form

        # Get checkbox values: default to '0' if not present
        key = (
            form.get('checkBdefault', '0'),
            form.get('Bkpimg', '0'),
            form.get('IA', '0'),
            form.get('bChoixDesign', '0')
        )

        switch = {
            ('0', '0', '0', '0'): lambda: Insert(0, 0, form['BkpPath'], form['nbPOSES'], 0, 0, form['NomConfig']),
            ('1', '0', '0', '0'): lambda: Insert(1, 0, form['BkpPath'], form['nbPOSES'], 0, 0, form['NomConfig']), 
            ('0', '1', '0', '0'): lambda: Insert(0, 1, form['BkpPath'], form['nbPOSES'], 0, 0, form['NomConfig']),
            ('0', '0', '1', '0'): lambda: Insert(0, 0, form['BkpPath'], form['nbPOSES'], 1, 0, form['NomConfig']),
            ('0', '0', '0', '1'): lambda: Insert(0, 0, form['BkpPath'], form['nbPOSES'], 0, 1, form['NomConfig']),
            ('1', '1', '1', '1'): lambda: Insert(1, 1, form['BkpPath'], form['nbPOSES'], 1, 1, form['NomConfig']),
            ('0', '0', '1', '1'): lambda: Insert(0, 0, form['BkpPath'], form['nbPOSES'], 1, 1, form['NomConfig']),
            ('0', '1', '1', '1'): lambda: Insert(0, 1, form['BkpPath'], form['nbPOSES'], 1, 1, form['NomConfig']),
            ('1', '0', '1', '1'): lambda: Insert(1, 0, form['BkpPath'], form['nbPOSES'], 1, 1, form['NomConfig']),
            ('1', '1', '0', '1'): lambda: Insert(1, 1, form['BkpPath'], form['nbPOSES'], 0, 1, form['NomConfig']),
            ('1', '1', '1', '0'): lambda: Insert(1, 1, form['BkpPath'], form['nbPOSES'], 1, 0, form['NomConfig']),
            ('1', '0', '0', '1'): lambda: Insert(1, 0, form['BkpPath'], form['nbPOSES'], 0, 1, form['NomConfig']),
            ('0', '1', '1', '0'): lambda: Insert(0, 1, form['BkpPath'], form['nbPOSES'], 1, 0, form['NomConfig']),
            ('0', '1', '0', '1'): lambda: Insert(0, 1, form['BkpPath'], form['nbPOSES'], 0, 1, form['NomConfig']),
            ('1', '0', '1', '0'): lambda: Insert(1, 0, form['BkpPath'], form['nbPOSES'], 1, 0, form['NomConfig']),
            ('1', '1', '0', '0'): lambda: Insert(1, 1, form['BkpPath'], form['nbPOSES'], 0, 0, form['NomConfig']),
            # You can add more combinations if needed
        }

        # Execute matching case or return error/fallback
        action = switch.get(key)
        if action:
            action()
            return redirect(url_for('index'))
        else:
            return render_template('create.html', error="Invalid combination")
    return render_template('create.html', name=name)


@app.route('/<int:config_id>/edit_configuration', methods=['GET', 'POST'])
def edit_configuration(config_id):
    if request.method == 'POST':
        # Check if request content-type is JSON
        if request.is_json:
            data = request.get_json()

            # Extract JSON data and update layers accordingly
            imagePath = data.get('imagePath')
            posX = data.get('posX')
            posY = data.get('posY')
            idDesign = data.get('idDesign')
            rowId = data.get('rowId')

            update_layer(imagePath, posX, posY, idDesign, rowId)

            # Return a JSON response for AJAX
            return jsonify({'success': True})

        else:
            # It's a form submission
            form = request.form

            key = (
                form.get('checkBdefault', '0'),
                form.get('Bkpimg', '0'),
                form.get('IA', '0'),
                form.get('bChoixDesign', '0')
            )

            switch = {
                ('0', '0', '0', '0'): lambda: update(0, 0, form['BkpPath'], form['dtDebut'], form['dtFin'], form['nbPOSES'], 0, 0, form['NomConfig'], config_id),
                ('1', '0', '0', '0'): lambda: update(1, 0, form['BkpPath'], form['dtDebut'], form['dtFin'], form['nbPOSES'], 0, 0, form['NomConfig'], config_id), 
                ('0', '1', '0', '0'): lambda: update(0, 1, form['BkpPath'], form['dtDebut'], form['dtFin'], form['nbPOSES'], 0, 0, form['NomConfig'], config_id),
                ('0', '0', '1', '0'): lambda: update(0, 0, form['BkpPath'], form['dtDebut'], form['dtFin'], form['nbPOSES'], 1, 0, form['NomConfig'], config_id),
                ('0', '0', '0', '1'): lambda: update(0, 0, form['BkpPath'], form['dtDebut'], form['dtFin'], form['nbPOSES'], 0, 1, form['NomConfig'], config_id),
                ('1', '1', '1', '1'): lambda: update(1, 1, form['BkpPath'], form['dtDebut'], form['dtFin'], form['nbPOSES'], 1, 1, form['NomConfig'], config_id),
                ('0', '0', '1', '1'): lambda: update(0, 0, form['BkpPath'], form['dtDebut'], form['dtFin'], form['nbPOSES'], 1, 1, form['NomConfig'], config_id),
                ('0', '1', '1', '1'): lambda: update(0, 1, form['BkpPath'], form['dtDebut'], form['dtFin'], form['nbPOSES'], 1, 1, form['NomConfig'], config_id),
                ('1', '0', '1', '1'): lambda: update(1, 0, form['BkpPath'], form['dtDebut'], form['dtFin'], form['nbPOSES'], 1, 1, form['NomConfig'], config_id),
                ('1', '1', '0', '1'): lambda: update(1, 1, form['BkpPath'], form['dtDebut'], form['dtFin'], form['nbPOSES'], 0, 1, form['NomConfig'], config_id),
                ('1', '1', '1', '0'): lambda: update(1, 1, form['BkpPath'], form['dtDebut'], form['dtFin'], form['nbPOSES'], 1, 0, form['NomConfig'], config_id),
                ('1', '0', '0', '1'): lambda: update(1, 0, form['BkpPath'], form['dtDebut'], form['dtFin'], form['nbPOSES'], 0, 1, form['NomConfig'], config_id),
                ('0', '1', '1', '0'): lambda: update(0, 1, form['BkpPath'], form['dtDebut'], form['dtFin'], form['nbPOSES'], 1, 0, form['NomConfig'], config_id),
                ('0', '1', '0', '1'): lambda: update(0, 1, form['BkpPath'], form['dtDebut'], form['dtFin'], form['nbPOSES'], 0, 1, form['NomConfig'], config_id),
                ('1', '0', '1', '0'): lambda: update(1, 0, form['BkpPath'], form['dtDebut'], form['dtFin'], form['nbPOSES'], 1, 0, form['NomConfig'], config_id),
                ('1', '1', '0', '0'): lambda: update(1, 1, form['BkpPath'], form['dtDebut'], form['dtFin'], form['nbPOSES'], 0, 0, form['NomConfig'], config_id),
            }

            action = switch.get(key)
            if action:
                action()
                if form.get('checkBdefault') == '1':
                    update_bdefault(config_id)

                return redirect(url_for('index'))
            else:
                return render_template('create.html', error="Invalid combination")
            
    config = get_all_configuration_from_id(config_id)
    design = get_design_linked_with_config(config_id)
    layers = get_layers(config_id)
    return render_template('edit_configuration.html', config=config, name = name, designs = design, layers = layers, config_id = config_id)

@app.route('/<int:config_id>/delete')
def delete(config_id):
    Delete(config_id)
    return redirect(url_for('index'))

if __name__ == "__main__":
    app.run(debug=True)