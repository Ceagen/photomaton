from flask import Flask,render_template,url_for,redirect,send_file,request,redirect,jsonify,session, flash,send_from_directory
import os
import sqlite3
from werkzeug.exceptions import abort
from werkzeug.security import generate_password_hash, check_password_hash
import subprocess
import platform
from functools import wraps
import sys
from pathlib import Path
import base64
from PIL import Image
import io
#from camera_controller import camera_controller

base_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'base'))
assets_path = os.path.abspath(os.path.join(os.path.dirname(__file__),'..','base','assets'))
UPLOAD_FOLDER = os.path.abspath(os.path.join(os.path.dirname(__file__),'..','base', 'Uploads'))
ALLOWED_EXTENSIONS = {'jpg', 'jpeg'}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
sys.path.append(base_path)

from printer import print_image
from bdd import *

name = get_nom()

def login_required(view_func):
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            flash('Veuillez vous connecter.', 'warning')
            return redirect(url_for('login'))
        return view_func(*args, **kwargs)
    return wrapper

app = Flask(__name__)
app.secret_key = 'd535091fec965e3ec840d8e48e00c26bec5d446277e57d90183fcf1385b16af0'

#permet a celui qui est connecter d'avoir access sur chacune des templates
@app.context_processor
def inject_user():
    return {
        'user': {
            'is_logged_in':'user_id' in session,
            'username': session.get('username')
        }
    }

@app.route('/Authentification', methods = ['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        pwd = request.form.get('password')
        user = getLogin(username)

        if user and check_password_hash(user['Mdp'], pwd):
            session['user_id'] = user['ID']
            session['username'] = user['Login']
            flash('Connecté avec succès !', 'success')
            return redirect(url_for('index'))
        else:
            flash('Identifiants invalides.', 'danger')
            return redirect(url_for('login'))

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/')
#@login_required
def index():
    photomaton = all_photomaton()
    photo = all_photo()
    config = all_configuration()

    return render_template('index.html', photo=photo, photomaton = photomaton, config = config, name = name)

@app.route('/photo/<int:photo_id>')
#@login_required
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

    return render_template('photo.html', photo_id=photo_id, images=image_filenames, details = details, name = name, Return = "index")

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

@app.route('/printer/<int:photo_id>', methods = ['GET','POST'])
def printer(photo_id):
    repertoire = get_folder_name_from_db(photo_id)
    Format = get_format(photo_id)
    printer = print_image(repertoire,Format)
    return "Printing started", 200

@app.route('/add', methods=['GET', 'POST'])
#@login_required
def add():
    if request.method == 'POST':
        form = request.form
        succes = insertConfig(form.get('checkBdefault'), form.get('Bkpimg'), form['BkpPath'], form['nbPOSES'], form.get('IA'), form.get('bChoixDesign'), form['NomConfig'])
        if succes:
            succes()
        return redirect(url_for('index'))
    return render_template('create.html', name=name, Return = "index")

@app.route('/<int:config_id>/edit_configuration', methods=['GET', 'POST'])
#@login_required
def edit_configuration(config_id):
    if request.method == 'POST':
            
        # It's a form submission
        form = request.form
        action = update(form.get('checkBdefault'),form.get('Bkpimg'), form['BkpPath'], form['dtDebut'], form['dtFin'], form['nbPOSES'], form.get('IA'), form.get('bChoixDesign'), form['NomConfig'], config_id)
        if action:
            action()
        if form.get('checkBdefault') == '1':
                update_bdefault(config_id)
        return redirect(url_for('index'))       
    config = get_all_configuration_from_id(config_id)
    design = get_design_linked_with_config(config_id)
    return render_template('edit_configuration.html', config=config, name = name, designs = design, config_id = config_id, Return = "index")

@app.route('/<int:config_id>/add/design', methods = ['GET', 'POST'])
@login_required
def addDesign(config_id):
    if request.method == "POST":
        form = request.form
        insertIntoDesign(form['nomDesign'],form['format'],form['background'],config_id)
        return redirect(url_for('edit_configuration', config_id = config_id))
    return render_template('createDesign.html', name = name, config_id = config_id)

"""@app.route('/<int:config_id>/edit_configuration/edit_design/<int:designs_id>/addLayer', methods = ['GET', 'POST'])
@login_required
def addLayer(designs_id, config_id):
    if request.method == 'POST':
        form = request.form
        insertIntoLayer(form['imagePath'],form['posX'],form['posY'],designs_id)
        return redirect(url_for('Design', config_id=config_id, designs_id=designs_id))
    return render_template('createLayer.html', name = name, config_id = config_id, Return = "design")"""

@app.route('/<int:config_id>/delete')
def delete(config_id):
    design_id = get_design_Id_linked_with_config(config_id)

    Delete(config_id)
    delDesignAssocieAConfig(config_id)
    delLayerAssocieADesign(design_id)
    return redirect(url_for('index'))

@app.route('/<int:config_id>/delete_design/<int:designs_id>')
def deleteDesign(designs_id,config_id):
    delete = delDesign(designs_id)
    if delete:
        delLayer(designs_id)
    return redirect(url_for('edit_configuration', config_id = config_id))

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/<int:config_id>/editeur_templates', methods=['GET', 'POST'])
def editeurTemplate(config_id):
    if request.method == 'POST':
        form = request.form

        uploaded_file = request.files.get('uploadBtn')
        selected_server_image = form.get('serverImage')

        background_blob = None

        # CASE 1 — Upload
        if uploaded_file and uploaded_file.filename:
            img = Image.open(uploaded_file).convert("RGBA")
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            background_blob = buf.getvalue()

        # CASE 2 — Server image
        elif selected_server_image:
            server_path = os.path.join(assets_path, selected_server_image)
            if os.path.exists(server_path):
                with Image.open(server_path) as img:
                    img = img.convert("RGBA")
                    buf = io.BytesIO()
                    img.save(buf, format="PNG")
                    background_blob = buf.getvalue()

        # CREATE DESIGN
        design_id = insertIntoDesign(
            form['nom'],
            form['format'],
            background_blob,   #BLOB
            config_id
        )
        
        #STORE IT
        session['design_id'] = design_id

        return redirect(url_for('editeurTemplate',config_id=config_id,design_id=design_id))

    #READ IT (NO DB CALL)
    design_id = session.get('design_id')
    server_images = os.listdir(UPLOAD_FOLDER) if os.path.exists(UPLOAD_FOLDER) else []
    return render_template('editeur_templates.html',config_id=config_id,server_images=server_images,design_id=design_id,name=name,mode="create",Return="config")


@app.route('/<int:config_id>/editeur_templates/<int:designs_id>',methods=['GET','POST'])
def edit_Template(config_id,designs_id):
    layers = get_layers(designs_id)
    design = getDesignById(designs_id, config_id)

    if not design:
        abort(404)

    background_b64 = None
    if design['Background']:
        background_b64 = base64.b64encode(design['Background']).decode('utf-8')

    layers_payload = []

    print(layers)

    for layer in layers:
        layers_payload.append({
            "id": layer['ID'],
            "image": base64.b64encode(layer['Image']).decode('utf-8'),
            "x": layer['PosX'],
            "y": layer['PosY'],
            "image_name": layer['ImageNom'],
        })

    return render_template("editeur_templates.html",config_id=config_id,design_id=designs_id,mode="edit",design_name=design['NomDesign'],design_format=design['Format'],background=background_b64,layers=layers_payload,Return="config")

@app.route('/list_images')
def list_images():
    folder = assets_path
    files = []
    for f in os.listdir(folder):
        if f.lower().endswith(('.png', '.jpg', '.jpeg', '.gif')):
            files.append(f)
    return jsonify(files)

@app.route('/base/assets/<path:filename>')
def serve_assets(filename):
    return send_from_directory(assets_path, filename)

def get_filenames(files):
    filenames = []
    for file in files:
        if file and file.filename:
            filenames.append(file.filename)
    return filenames

#upload folder image selection handler
@app.route('/upload', methods=['POST'])
#@login_required
def upload():
    files = request.files.getlist('files[]')
    filenames = get_filenames(files)
    return jsonify({"files": filenames})

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)

@app.route('/saveTemplate/<int:design_id>', methods=['POST'])
def saveTemplate(design_id):
    data = request.get_json()

    layers = data.get('layers', [])
    background = data.get('background')

    #Save background ONCE (if exists)
    if background:
        bg_source = None
        server_path = os.path.join(assets_path, background)
        upload_path = os.path.join(UPLOAD_FOLDER, background)

        if os.path.exists(server_path):
            bg_source = server_path
        elif os.path.exists(upload_path):
            bg_source = upload_path

        if bg_source:
            with Image.open(bg_source) as img:
                img = img.convert("RGBA")
                buf = io.BytesIO()
                img.save(buf, format="PNG")
                bg_binary = buf.getvalue()

            updateDesignBackground(design_id, bg_binary)

    #Insert user layers ONLY
    for layer in layers:
        header, encoded = layer['image'].split(",", 1)
        binary_image = base64.b64decode(encoded)

        insertIntoLayer(
            binary_image,
            layer['x'],
            layer['y'],
            design_id,
            layer['image_name']
        )

    return jsonify({"success": True})

@app.route('/update-template', methods=['POST'])
def update_template():
    data = request.json

    d = data['design']
    updateDesign(d['name'], d['format'], d['background'], d['id'])

    # 1️⃣ UPDATE existing layers
    for layer in data['layers']:
        if not layer['isNew']:
            update_layer(
                None,
                layer['posX'],
                layer['posY'],
                d['id'],
                layer['id']
            )

    # 2️⃣ INSERT new layers
    for layer in data['layers']:
        if layer['isNew']:
            insertIntoLayer(
                layer['image'],   # base64 → decode before insert
                layer['posX'],
                layer['posY'],
                d['id'],
                layer['image_name']
            )

    # 3️⃣ DELETE removed layers
    for layer_id in data.get('deletedLayers', []):
        delete_layer(layer_id)

    return jsonify(success=True)

@app.route('/base/captures/<template>/<filename>')
#@login_required
def serve_captures(template, filename):
    folder = os.path.abspath(os.path.join(os.path.dirname(__file__),'..','base','captures',template))
    return send_from_directory(folder, filename)

#### <CAMERA ####
"""@app.route('/get_camera_settings')
#@login_required
def get_camera_settings():
    settings = camera_controller.get_camera_settings()
    return jsonify(settings)

@app.route('/set_camera_setting', methods=['POST'])
#@login_required
def set_camera_setting():
    data = request.get_json()
    result = camera_controller.set_camera_setting(data.get('name'), data.get('value'))
    return jsonify(result)

@app.route('/capture_test')
#@login_required
def capture_test():
    result = camera_controller.capture_test(UPLOAD_FOLDER)
    if result.get('success'):
        result['url'] = url_for('uploaded_file', filename=result['filename'])
    return jsonify(result)"""

@app.route('/start_photomaton', methods=['POST'])
#@login_required
def start_photomaton():
    """Créer le fichier start.txt pour démarrer le photomaton"""
    try:
        # Chemin vers le fichier start.txt
        start_file_path = os.path.join(base_path, 'start.txt')
        with open(start_file_path, 'w') as f:
            pass  # Fichier créé vide
        # Vérifier que le fichier a été créé
        if os.path.exists(start_file_path):
            return jsonify({
                'success': True, 
                'message': f'Photomaton démarré - fichier créé: {start_file_path}'
            })
        else:
            return jsonify({
                'success': True, 
                'error': 'Go!'
            })
            
    except Exception as e:
        return jsonify({
            'success': False, 
            'error': f'Erreur: {str(e)}'
        })

#### CAMERA/> ####

if __name__ == "__main__":
    app.run(debug=True)