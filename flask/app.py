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

def admin_required(view_func):
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            flash('Veuillez vous connecter.', 'warning')
            return redirect(url_for('login'))
        # On vérifie si le rôle enregistré en session est bien 'admin'
        if session.get('role') != 'admin':
            flash('Accès refusé : réservé aux administrateurs.', 'danger')
            return redirect(url_for('index'))
        return view_func(*args, **kwargs)
    return wrapper

app = Flask(__name__)
app.secret_key = 'd535091fec965e3ec840d8e48e00c26bec5d446277e57d90183fcf1385b16af0'

#permet a celui qui est connecter d'avoir access sur chacune des templates
@app.context_processor
def inject_user():
    """Permet d'utiliser l'objet 'current_user' dans n'importe quel template HTML."""
    return {
        'current_user': {
            'is_logged_in': 'user_id' in session,
            'username': session.get('username'),
            'role': session.get('role')
        }
    }

@app.route('/Authentification', methods=['GET', 'POST'])
def login():
    # Si l'utilisateur est déjà connecté, on l'envoie direct à l'index
    if 'user_id' in session:
        return redirect(url_for('index'))

    if request.method == 'POST':
        # 1. On récupère proprement les données du formulaire
        username = request.form.get('username')
        pwd = request.form.get('password')
        
        # 2. On cherche l'utilisateur via la fonction getLogin (de bdd.py)
        user = getLogin(username)

        # 3. Vérification de sécurité
        # check_password_hash compare le texte clair (pwd) avec le hash (user['Mdp'])
        if user and check_password_hash(user['Mdp'], pwd):
            # On vide la session avant de la remplir pour éviter les vieux résidus
            session.clear()
            
            # On remplit la session avec les noms exacts utilisés partout ailleurs
            session['user_id'] = user['ID']
            session['username'] = user['Login']
            
            # Gestion du rôle : si c'est vide en BDD, on met 'user' par défaut
            session['role'] = user['Role'] if user['Role'] else 'user'

            flash('Heureux de vous revoir, ' + user['Login'] + ' !', 'success')
            return redirect(url_for('index'))
        
        else:
            # 4. En cas d'erreur
            flash('Identifiant ou mot de passe invalide.', 'danger')
            # On redirige vers la même page pour vider le formulaire
            return redirect(url_for('login'))

    return render_template('login.html')

@app.route('/Inscription', methods=['GET', 'POST'])
def register():
    # SÉCURITÉ : On utilise session.get('username') au lieu de current_user
    # Seul l'admin a le droit d'accéder à cette page
    if session.get('role') != 'admin':
        flash("Accès refusé. Seul l'administrateur peut créer des comptes.", "danger")
        return redirect(url_for('index'))

    if request.method == 'POST':
        username = request.form.get('username')
        pwd = request.form.get('password')
        
        # 1. Vérification via ta fonction existante si l'utilisateur existe déjà
        if getLogin(username):
            flash(f"Désolé, l'utilisateur '{username}' existe déjà.", 'danger')
        else:
            # 2. Appel de ta fonction register_user pour enregistrer en base
            if register_user(username, pwd):
                flash(f"Le compte pour '{username}' a été créé avec succès !", 'success')
                # L'admin a fini, on le ramène à l'accueil
                return redirect(url_for('index'))
            else:
                flash('Une erreur technique est survenue lors de la création.', 'danger')
                
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/')
#@login_required
def index():
    photomatons = all_photomaton()
    photo = all_photo()
    config = all_configuration()

    pm_data = photomatons[0] if photomatons else {'Nom': 'Non configuré', 'nbPhotoLeft': 0}

    # Sécurité : si la BDD est vide, on crée des listes vides pour éviter le crash du HTML
    return render_template('index.html', photo=photo, photomaton = pm_data, config = config, name = name)

@app.route('/photo/<int:photo_id>')
def photo(photo_id):
    # 1. Récupérer le nom du dossier (la date) depuis la BDD
    folder_name = get_folder_name_from_db(photo_id)
    
    # 2. Reconstruire le chemin RELATIF par rapport à ton projet
    # On part de base_path (déjà défini en haut de ton app.py)
    local_path = os.path.normpath(os.path.join(base_path, 'Capture', 'Photos', folder_name))

    # Debug pour vérifier dans ton terminal
    print(f"DEBUG PHOTO: Tentative d'accès à -> {local_path}")

    if not os.path.exists(local_path):
        # Si le dossier /Photos/ n'existe pas, on tente le dossier parent
        local_path = os.path.normpath(os.path.join(base_path, 'Capture', folder_name))

    if not os.path.exists(local_path):
        return f"Dossier introuvable localement : {local_path}", 404

    # 3. Lister les images normalement
    image_filenames = [
        f for f in os.listdir(local_path)
        if f.lower().endswith(('.jpg', '.jpeg', '.png', '.gif'))
    ]

    details = detail_photo(photo_id)
    return render_template('photo.html', photo_id=photo_id, images=image_filenames, details=details, name=name, Return = "index")

@app.route('/thumbnail/<int:photo_id>')
def display_photo(photo_id):
    # 1. Récupérer le chemin brut (peut être /home/... ou C:\Users\...)
    raw_path = get_full_folder_from_db(photo_id)
    if not raw_path:
        return abort(404)

    # 2. Extraire uniquement le nom du dossier (ex: 2026_01_11_21_12_06)
    folder_name = os.path.basename(raw_path.strip().rstrip('/\\'))

    # 3. Reconstruire le chemin local vers tes captures
    # On cherche dans base/captures/NOM_DOSSIER
    true_path = os.path.normpath(os.path.join(base_path, 'captures', folder_name))

    # 4. Chercher l'image à afficher (print.jpg ou la première image du dossier)
    if os.path.exists(true_path):
        # On essaie de trouver print.jpg qui est l'image finale
        print_file = os.path.join(true_path, 'print.jpg')
        if os.path.exists(print_file):
            return send_file(print_file)
        
        # Si print.jpg n'existe pas, on cherche n'importe quelle image .jpg
        for root, dirs, files in os.walk(true_path):
            images = [f for f in files if f.lower().endswith(('.jpg', '.png'))]
            if images:
                images.sort()
                return send_file(os.path.join(root, images[0]))

    # Si rien n'est trouvé, on renvoie une image vide ou erreur
    return abort(404)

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
#@login_required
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

        return redirect(url_for('edit_Template',config_id=config_id,design_id=design_id))
    
    design_id = int(getDesignId()) +1
    server_images = os.listdir(UPLOAD_FOLDER) if os.path.exists(UPLOAD_FOLDER) else []
    return render_template('editeur_templates.html',config_id=config_id,server_images=server_images,design_id=design_id,name=name,mode="create",Return="config")


@app.route('/<int:config_id>/editeur_templates/<int:design_id>', methods=['GET', 'POST'])
def edit_Template(config_id, design_id):
    if request.method == 'POST':
        form = request.form

        uploaded_file = request.files.get('uploadBtn')
        selected_server_image = form.get('serverImage')

        background_blob = None
        background_changed = False

        # UPLOAD BACKGROUND
        if uploaded_file and uploaded_file.filename:
            img = Image.open(uploaded_file).convert("RGBA")
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            background_blob = buf.getvalue()
            background_changed = True

        # SERVER BACKGROUND
        elif selected_server_image:
            server_path = os.path.join(assets_path, selected_server_image)
            if os.path.exists(server_path):
                with Image.open(server_path) as img:
                    img = img.convert("RGBA")
                    buf = io.BytesIO()
                    img.save(buf, format="PNG")
                    background_blob = buf.getvalue()
                    background_changed = True

        # UPDATE DESIGN
        updateDesign(
            form['nom'],
            form['format'],
            background_blob if background_changed else None,
            design_id
        )

        return redirect(
            url_for('edit_Template', config_id=config_id, design_id=design_id)
        )

    # ---------- GET ----------
    layers = get_layers(design_id)
    design = getDesignById(design_id, config_id)

    layers_payload = []

    background_b64 = None
    if design['Background']:
        background_b64 = base64.b64encode(design['Background']).decode('utf-8')

    for layer in layers:
        layers_payload.append({
            "id": layer['ID'],
            "image": base64.b64encode(layer['Image']).decode('utf-8'),
            "x": layer['PosX'],
            "y": layer['PosY'],
            "image_name": layer['ImageNom'],
        })

    return render_template("editeur_templates.html",mode="edit",design_id=design_id,design_name=design['NomDesign'],design_format=design['Format'],layers=layers_payload, name=name,background=background_b64, Return="config",config_id=config_id)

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

@app.route('/update_template', methods=['POST'])
def update_template():
    data = request.get_json(silent=True)
    print("RAW DATA:", data)
    if not data:
        return jsonify(error="Invalid JSON"), 400

    design_id = data['design']['id']

    for layer in data.get('existingLayers', []):
        image_data_url = layer.get('image')

        if image_data_url:
            header, encoded = image_data_url.split(',', 1)
            binary_image = base64.b64decode(encoded)
        else:
            binary_image = None  # optional, see note below

        update_layer(
            binary_image,
            layer['posX'],
            layer['posY'],
            design_id,
            layer['id']
        )


    # INSERT NEW
    for layer in data.get('newLayers', []):
        image_data = layer['image']
        print(f"image data : {image_data}")
        if ',' in image_data:
            _, image_data = image_data.split(',', 1)

        binary_image = base64.b64decode(image_data)

        insertIntoLayer(
            binary_image,
            layer['posX'],
            layer['posY'],
            design_id,
            layer.get('image_name')
        )

    # DELETE
    for layer_id in data.get('deletedLayers', []):
        delLayer(layer_id)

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