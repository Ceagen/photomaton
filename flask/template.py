from flask import (
    Blueprint, request, jsonify, render_template,
    redirect, url_for, send_from_directory
)
import os, io, base64
from PIL import Image
from bdd import (
    insertIntoDesign, updateDesign, updateDesignBackground,
    insertIntoLayer, get_layers, getDesignById, getDesignId
)

assets_path = os.path.abspath(os.path.join(os.path.dirname(__file__),'..','base','assets'))
UPLOAD_FOLDER = os.path.abspath(os.path.join(os.path.dirname(__file__),'..','base', 'Uploads'))

templates_bp = Blueprint(
    'templates',
    __name__
)

@templates_bp.route('/<int:config_id>/editeur_templates/<int:design_id>', methods=['GET', 'POST'])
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
            form['nbposes'],
            design_id
        )

        return redirect(
            url_for('edit_Template', config_id=config_id, design_id=design_id)
        )

    # ---------- GET ----------
    layers = get_layers(design_id)
    design = getDesignById(design_id, config_id)
    format = get_format()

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

    return render_template("editeur_templates.html",mode="edit",design_id=design_id,design_nbposes=design['NBPOSES'],design_name=design['NomDesign'],design_format=design['Format'],layers=layers_payload, name=name,background=background_b64, Return="config",config_id=config_id, formats=format)

@templates_bp.route('/list_images')
def list_images():
    folder = assets_path
    files = []
    for f in os.listdir(folder):
        if f.lower().endswith(('.png', '.jpg', '.jpeg', '.gif')):
            files.append(f)
    return jsonify(files)