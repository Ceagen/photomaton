import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from flask import Flask,render_template,url_for,redirect,send_file,request,redirect,jsonify,session, flash,send_from_directory,current_app
import sqlite3
from werkzeug.exceptions import abort
from werkzeug.security import generate_password_hash, check_password_hash
import subprocess
import platform
from functools import wraps
from pathlib import Path
import base64
from PIL import Image
import io
#from camera_controller import camera_controller

base_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'base'))
assets_path = os.path.abspath(os.path.join(os.path.dirname(__file__),'..','base','assets'))
UPLOAD_FOLDER = os.path.abspath(os.path.join(os.path.dirname(__file__),'..','base', 'Uploads'))
ALLOWED_EXTENSIONS = {'jpg', 'jpeg'}
#Option pour activer les opérations relatives à l'appareil photo
CAMERA = False

if CAMERA:
    from camera_controller import camera_controller

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

#from printer import print_image
from bdd import *

name = get_nom()

def admin_required(view_func):
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            flash('Veuillez vous connecter.', 'warning')
            return redirect(url_for('login'))
        # On vérifie si le rôle enregistré en session est bien 'admin'
        if 'admin' not in session.get('permissions', []):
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

            if user['Role']:
                 session['permissions'] = user['Role'].split(',')
            else:
                 session['permissions'] = []

            flash('Heureux de vous revoir, ' + user['Login'] + ' !', 'success')
            return redirect(url_for('index'))
        
        else:
            # 4. En cas d'erreur
            flash('Identifiant ou mot de passe invalide.', 'danger')
            # On redirige vers la même page pour vider le formulaire
            return redirect(url_for('login'))

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out.', 'info')
    return redirect(url_for('login'))
    
@app.route('/')
@admin_required
def index():
    # 1. On récupère les données et on s'assure que ce sont des listes (même vides)
    try:
        photomatons = photomaton() or []
        raw_photos = all_photo() or []
        config = all_configuration() or []
        formats = getAllFormat() or []
    except Exception as e:
        print(f"Erreur lors de la récupération des données : {e}")
        photomatons, raw_photos, config = [], [], []


    processed_photos = []
    for p in raw_photos:
        # On transforme l'objet SQL en dictionnaire pour pouvoir ajouter des clés
        photo_dict = dict(p)
        
        folder_name = os.path.basename(p['Repertoire'] .strip().rstrip('/\\'))
        directory = os.path.join(base_path, 'captures', folder_name)

        # FILTER HERE
        if not os.path.isdir(directory):
            break

        photo_dict['folder_name'] = folder_name
        processed_photos.append(photo_dict)

    pm_data = photomatons if photomatons else {'Nom': 'Non configuré', 'nbPhotoLeft': 0}

    return render_template('index.html', photo=processed_photos,photomatons = photomatons,photomaton=pm_data,config=config, name=name, formats=formats)

@app.route('/admin/utilisateurs',  methods=['GET','POST'])
@admin_required
def liste_utilisateurs():

    if request.method== 'POST':
        username= request.form.get('username')
        pwd = request.form.get('password')
        roles =request.form.get('roles')
        confirmer_mdp =request.form.get('confirmer_mdp')

        if pwd!=confirmer_mdp:
            flash("les deux mot de passe ne sont pas identique")
            return redirect(url_for('liste_utilisateurs'))


        if not username or not pwd:
            flash("c'est champt sont obligatoire","warning")
            return redirect(url_for('liste_utilisateurs'))
        
        if not roles:
            flash("veuillez choisir au moin un droit")
            return redirect(url_for('liste_utilisateurs'))
        
        if getLogin(username):
            flash(f"le nom que vous avez choisi {username} existe deja")
            return redirect(url_for('liste_utilisateurs'))
        
        hashed_pwd = generate_password_hash(pwd)
        role_string=",".join(roles)


        if register_user(username, hashed_pwd , role_string):
            flash('Compre crée avec succès')
        else:
            flash("erreur dans la création de votre compte","danger")
        
        return redirect(url_for('liste_utilisateurs'))


    """Affiche la liste de tous les utilisateurs (pour l'admin)."""
    # Appel de la fonction all_users que tu as ajoutée dans bdd.py
    utilisateurs = all_users()
    return render_template('user.html', users=utilisateurs, name=name,Return="index")

@app.route('/photo/<int:photo_id>')
@admin_required
def photo(photo_id):
    try:
        # 1. Récupérer le nom brut depuis 
        raw_folder_path = get_folder_name_from_db(photo_id)
        
        if not raw_folder_path:
            return "Aucun répertoire enregistré pour cette photo.", 404

        # 2. Nettoyage : On ne garde que le nom du dossier final (ex: 2025_09_19_00_32_02)
        # Cela évite d'envoyer un chemin Linux complet dans l'URL
        folder_name = os.path.basename(raw_folder_path.strip('/'))

        # 3. Tentative de localisation du dossier sur le serveur
        # On teste les deux chemins possibles que tu as mentionnés
        path_options = [
            os.path.join(base_path, 'captures', folder_name),
            os.path.join(base_path, 'captures', 'Photos', folder_name)
        ]

        local_path = None
        for path in path_options:
            if os.path.exists(path):
                local_path = path
                break

        if not local_path:
            print(f"ERREUR : Dossier introuvable. Tenté : {path_options}")
            return f"Dossier introuvable sur le serveur ({folder_name})", 404

        # 4. Liste des images valides
        image_filenames = [
            f for f in os.listdir(local_path)
            if f.lower().endswith(('.jpg', '.jpeg', '.png', '.gif'))
        ]
        image_filenames.sort() # Optionnel : pour les avoir dans l'ordre (0.jpg, 1.jpg...)

        # 5. Récupération des détails pour le tableau
        details = detail_photo(photo_id)

        # 6. Envoi au template
        return render_template(
            'photo.html', 
            photo_id=photo_id, 
            images=image_filenames, 
            details=details, 
            name=name,
            folder_name=folder_name, # CRUCIAL pour url_for('serve_image')
            Return="index"
        )

    except Exception as e:
        print(f"ERREUR CRITIQUE ROUTE PHOTO : {e}")
        return f"Erreur interne : {str(e)}", 500

@app.route('/serve_image/<int:photo_id>/<folder_name>/<filename>')
@admin_required
def serve_image(photo_id, folder_name, filename):
    # Path to captures
    directory = os.path.join(base_path, 'captures', folder_name)
    return send_from_directory(directory, filename)

@app.route('/printer/<int:photo_id>', methods = ['GET','POST'])
@admin_required
def printer(photo_id):
    repertoire = get_folder_name_from_db(photo_id)
    Format = get_format(photo_id)
    printer = print_image(repertoire,Format)
    return "Printing started", 200

@app.route('/add', methods=['GET', 'POST'])
@admin_required
def add():
    if request.method == 'POST':
        form = request.form
        succes = insertConfig(form.get('checkBdefault'), form.get('Bkpimg'), form['BkpPath'], form.get('IA'), form.get('bChoixDesign'), form['NomConfig'], form['Prix'])
        if succes:
            succes()
        return redirect(url_for('index'))
    return render_template('create.html', name=name, Return = "index")

@app.route('/<int:config_id>/edit_configuration', methods=['GET', 'POST'])
@admin_required
def edit_configuration(config_id):
    if request.method == 'POST':
            
        # It's a form submission
        form = request.form
        action = updateConfig(form.get('checkBdefault'),form.get('Bkpimg'), form['BkpPath'], form['dtDebut'], form['dtFin'], form.get('IA'), form.get('bChoixDesign'), form['NomConfig'], form['Prix'], config_id)
        if action:
            action()
        if form.get('checkBdefault') == '1':
                update_bdefault(config_id)
        return redirect(url_for('index'))       
    config = get_all_configuration_from_id(config_id)
    design = get_design_linked_with_config(config_id)
    return render_template('edit_configuration.html', config=config, name = name, designs = design, config_id = config_id, Return = "index")

@app.route('/<int:config_id>/add/design', methods = ['GET', 'POST'])
@admin_required
def addDesign(config_id):
    if request.method == "POST":
        form = request.form
        insertIntoDesign(form['nomDesign'],form['format'],form['background'],config_id)
        return redirect(url_for('edit_configuration', config_id = config_id))
    return render_template('createDesign.html', name = name, config_id = config_id)

@app.route('/<int:config_id>/delete')
#@admin_required
def delete(config_id):
    design_id = get_design_Id_linked_with_config(config_id)

    Delete(config_id)
    delDesignAssocieAConfig(config_id)
    delLayerAssocieADesign(design_id)
    return redirect(url_for('index'))

@app.route('/delete_design/<int:designs_id>', methods=['POST'])
#@admin_required
def deleteDesign(designs_id):
    delDesign(designs_id)
    delLayerAssocieADesign(designs_id)
    return jsonify({
        "success": True,
    })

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
@admin_required
def list_images():
    folder = assets_path
    files = []
    for f in os.listdir(folder):
        if f.lower().endswith(('.png', '.jpg', '.jpeg', '.gif')):
            files.append(f)
    return jsonify(files)

@app.route('/base/assets/<path:filename>')
@admin_required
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
@admin_required
def upload():
    files = request.files.getlist('files[]')
    filenames = get_filenames(files)
    return jsonify({"files": filenames})

@app.route('/uploads/<filename>')
@admin_required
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
@admin_required
def serve_captures(template, filename):
    folder = os.path.abspath(os.path.join(os.path.dirname(__file__),'..','base','captures',template))
    return send_from_directory(folder, filename)

@app.route('/printerStatus', methods=['POST'])
def changePrinterStatus():
    data = request.get_json(silent=True)

    newvalue = int(data.get('newPrintStatus'))

    updatePrinterStatus(newvalue)

    return jsonify({"success": True})

@app.route('/changeIndexFormat', methods=['POST'])
def changeIndexFormat():
    data = request.get_json(silent=True)

    updateFormatPageIndex(data['newDefautIndex'])

    return jsonify({"succes": True})

#### <CAMERA ####
if CAMERA:
    @app.route('/get_camera_settings')
    @admin_required
    def get_camera_settings():
        settings = camera_controller.get_camera_settings()
        return jsonify(settings)

    @app.route('/set_camera_setting', methods=['POST'])
    @admin_required
    def set_camera_setting():
        data = request.get_json()
        result = camera_controller.set_camera_setting(data.get('name'), data.get('value'))
        return jsonify(result)

    @app.route('/capture_test')
    @admin_required
    def capture_test():
        result = camera_controller.capture_test(UPLOAD_FOLDER)
        if result.get('success'):
            result['url'] = url_for('uploaded_file', filename=result['filename'])
        return jsonify(result)

    @app.route('/start_photomaton', methods=['POST'])
    @admin_required
    def start_photomaton():
        #Créer le fichier start.txt pour démarrer le photomaton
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

@app.route('/prompt')
def prompt():
    prompts = getAllPrompts()

    # MAINTENANT seulement on peut créer poses
    poses = {
        p["ID"]: int(session.get(f"pose_prompt_{p['ID']}", 0))
        for p in prompts
    }

    return render_template(
        "prompt.html",
        prompts=prompts,
        poses=poses,
        name = name
    )

@app.route('/prompt/<int:prompt_id>/edit', methods=['GET', 'POST'])
def modifier_prompt(prompt_id):
    if request.method =="POST":

        positive = request.form.get("positive")
        negative = request.form.get("negative")

        updatePrompt(positive,negative,prompt_id)

        return redirect(url_for('prompt'))
    
    #sinon on fait juste un affichage normal si il ne soumet pas de modification
    prompt= getPromptFromId(prompt_id)

    ##liste de suggestion des positive
    rows_positive = getPromptPositiveNotNull()

    positive_suggestion =[row["positive"] for row in rows_positive]
               
    #liste de suggestion des negative
    rows_negative = getPromptNegativeNotNull()

    negative_suggestion= [row["negative"] for row in rows_negative]
    return render_template("modifier_prompt.html", prompt=prompt , positive_suggestion=positive_suggestion , negative_suggestion=negative_suggestion, name = name)


@app.route('/prompt/<int:prompt_id>/test', methods=['GET','POST'])
def utiliser_prompt(prompt_id):
    # SAUVEGARDE : Si on vient du formulaire de modification, on enregistre d'abord
    if request.method == "POST":
        positive = request.form.get("positive")
        negative = request.form.get("negative")
        # On met à jour la BDD avec les textes saisis dans le textarea
        updatePrompt(positive,negative,prompt_id)

    # On récupère le prompt mis à jour
    prompt = getPromptFromId(prompt_id)

    if not prompt:
        flash("Prompt introuvable", "danger")
        return redirect(url_for('prompt'))
    
    # Vérification de la pose en session
    pose_id = session.get(f"pose_prompt_{prompt_id}")

    if not pose_id or pose_id == 0:
        flash("Erreur : Vous devez choisir une pose dans la liste avant de tester.", "warning")
        return redirect(url_for('modifier_prompt', prompt_id=prompt_id))

    # Préparation de l'image
    nom_image = secure_filename(f"{prompt['name']}.ia.jpg")

    analyse = {
        "positive_longeur": len(prompt["positive"] or ""),
        "negative_longeur": len(prompt["negative"] or ""),
        "est_positive": bool((prompt["positive"] or "").strip()),
        "est_negative": bool((prompt["negative"] or "").strip()),
        "status": "Prêt pour l'utilisation IA" if prompt["positive"] else "Prompt incomplet"
    }

    prompt_instruction = {
        "name": prompt["name"],
        "positive": prompt["positive"],
        "negative": prompt["negative"]
    }

    # Génération de l'image
    try:
        save_ia_image(
            capture_path=os.path.join(base_path, "ia_images"),
            index=pose_id,
            prompt=prompt_instruction,
            filename=nom_image
        )
    except Exception as e:
        flash(f"Erreur lors de la génération IA : {str(e)}", "danger")

    return render_template(
        "prompt_test.html",
        prompt=prompt,
        analyse=analyse,
        nom_image=nom_image,
        name = name
    )

@app.route("/ia/<path:nom_image>")
def image_ia(nom_image):
    return send_from_directory(
        os.path.join(base_path, "ia_images"),
        nom_image
    )

@app.route('/prompt/<int:prompt_id>/pose', methods=['POST'])
def enregistrer_pose(prompt_id):
    pose_id = request.form.get("pose_id", type=int)

    if pose_id is None:
        return jsonify({"success": False, "error": "Pose invalide"}), 400

    # On enregistre en session
    session[f"pose_prompt_{prompt_id}"] = pose_id

    # On renvoie une réponse JSON (pas de redirection)
    return jsonify({"success": True})

if __name__ == "__main__":
    app.run(debug=True)
