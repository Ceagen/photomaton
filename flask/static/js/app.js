document.addEventListener('DOMContentLoaded', () => {
    btn_Print = document.getElementById('imprimer')
    document.querySelectorAll('.img-photo').forEach(image => {
        image.addEventListener('click', () => {
            image.classList.toggle('open');
            document.body.style.overflow = image.classList.contains('open') ? 'hidden' : '';
        });
    });

    const forms = document.querySelectorAll('.needs-validation');

    Array.from(forms).forEach(function (form) {
        form.addEventListener('submit', function (event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        }, false);
    });

    const userIcon = document.getElementById('userIcon');
    const loginOverlay = document.getElementById('loginOverlay');
    const closeLogin = document.getElementById('closeLogin');

    userIcon.addEventListener('click', () => {
        loginOverlay.style.display = 'flex';
    });

    closeLogin.addEventListener('click', () => {
        loginOverlay.style.display = 'none';
    });

    // Optional: close if clicking outside form
    loginOverlay.addEventListener('click', (e) => {
        if (e.target === loginOverlay) {
            loginOverlay.style.display = 'none';
        }
    });

    const selectPhotoOption = document.querySelector(".selectPhotoButton")
    const photoDisplay = document.querySelector(".selection_photo_display")

    selectPhotoOption.addEventListener('click', ()=>{
        photoDisplay.classList.remove('close');
        photoDisplay.classList.add('open');
    })

    document.getElementById('DefautTemplate').addEventListener('click', ()=>{
            if(document.getElementById('DefautTemplate').value == 1){
                document.getElementById('dates').style.display == 'none'
                document.getElementById('dates1').style.display == 'none'
            }
    })

    document.getElementById('serverBtn').addEventListener('click', (e) => {
        e.preventDefault(); // prevent form submit
        fetch('/list_images')
            .then(res => res.json())
            .then(images => {
                const container = document.querySelector('.Images');
                container.innerHTML = ''; 
                if (container.style.display !== 'block') {
                    container.style.display = 'block';
                }
            
                let selectedEl = null; // track the current selected element
            
                images
                .filter(img => img.toLowerCase().endsWith('.jpg') || img.toLowerCase().endsWith('.jpeg'))
                .forEach(img => {
                    const el = document.createElement('img');
                    el.src = '/base/assets/' + img;
                    el.style.width = '100px';
                    el.style.margin = '5px';
                    el.style.cursor = 'pointer';
                    el.style.border = '2px solid transparent';
                
                    el.onclick = () => {
                        // remove highlight
                        if (selectedEl) {
                            selectedEl.style.border = '2px solid transparent';
                        }
                    
                        // highlight current
                        el.style.border = '2px solid blue';
                        selectedEl = el;
                    
                        // save URL
                        selectedImageUrl = el.src;
                        document.getElementById("selectedImage").value = img;
                    
                        console.log("Background Selected:", selectedImageUrl);
                    
                        // === SET CANVAS BACKGROUND ===
                        fabric.Image.fromURL(selectedImageUrl, function (bg) {
                            // scale background to fit canvas
                            const scaleX = canvas.width / bg.width;
                            const scaleY = canvas.height / bg.height;
                            const scale = Math.max(scaleX, scaleY); // cover
                        
                            bg.scale(scale);
                            canvas.setBackgroundImage(bg, canvas.renderAll.bind(canvas), {
                                originX: 'center',
                                originY: 'center',
                                left: canvas.width / 2,
                                top: canvas.height / 2
                            });
                        });
                    };
                    container.appendChild(el);
                });
            });
        
        photoDisplay.classList.remove('open');
        photoDisplay.classList.add('close');
    });
    function setPredefinedSlotBackgrounds() {
        let currentTemplate = formatSelect.value;
        const slots = templateSlots[currentTemplate] || templateSlots["default"];
        
        switch(currentTemplate){
            case "2xPaysage":
                slots.forEach((slot, index) => {
                    // Auto-pick an image based on slot index
                    const imgPath = `/base/captures/2xPayage/${index + 1}.jpg`; 
                    // Example: slot1.jpg, slot2.jpg, slot3.jpg ...
                        
                    fabric.Image.fromURL(imgPath, function (image) {
                        // rotate 270° around center 
                        image.set({ originX: "center", originY: "center" }); 
                        image.rotate(270); 
                        // get rotated bounding box 
                        const bounds = image.getBoundingRect(); 
                        // scale so it fits (contain, no crop) 
                        const scaleX = slot.width / bounds.width; 
                        const scaleY = slot.height / bounds.height; 
                        const scale = Math.max(scaleX, scaleY);
                    
                        image.scale(scale)

                        const offsetX = slot.left + slot.width / 2; 
                        const offsetY = slot.top + slot.height / 2;
                        image.set({ 
                            left: offsetX, 
                            top: offsetY, 
                            originX: "center", 
                            originY: "center", 
                            selectable: false, 
                            evented: false, 
                        }); 
                        // Clip to slot 
                        image.clipPath = new fabric.Rect({ 
                            left: slot.left,
                            top: slot.top, 
                            width: slot.width, 
                            height: slot.height, 
                            absolutePositioned: true, 
                        });
                    
                        // add to canvas
                        canvas.add(image);
                        canvas.sendToBack(image); // make sure it stays behind
                        canvas.renderAll();
                    });
                });
            break;
            default:
                slots.forEach((slot, index) => {
                    // Auto-pick an image based on slot index
                    const imgPath = `/base/captures/2xPayage/${index + 1}.jpg`; 
                    // Example: slot1.jpg, slot2.jpg, slot3.jpg ...
                        
                    fabric.Image.fromURL(imgPath, function (image) {
                        // rotate 270° around center 
                        image.set({ originX: "center", originY: "center" }); 
                        image.rotate(270); 
                        // get rotated bounding box 
                        const bounds = image.getBoundingRect(); 
                        // scale so it fits (contain, no crop) 
                        const scaleX = slot.width / bounds.width; 
                        const scaleY = slot.height / bounds.height; 
                        const scale = Math.max(scaleX, scaleY);
                    
                        image.scale(scale)

                        const offsetX = slot.left + slot.width / 2; 
                        const offsetY = slot.top + slot.height / 2;
                        image.set({ 
                            left: offsetX, 
                            top: offsetY, 
                            originX: "center", 
                            originY: "center", 
                            selectable: false, 
                            evented: false, 
                        }); 
                        // Clip to slot 
                        image.clipPath = new fabric.Rect({ 
                            left: slot.left,
                            top: slot.top, 
                            width: slot.width, 
                            height: slot.height, 
                            absolutePositioned: true, 
                        });
                    
                        // add to canvas
                        canvas.add(image);
                        canvas.sendToBack(image); // make sure it stays behind
                        canvas.renderAll();
                    });
                });
        }
    }

    // --- Fabric.js setup ---
    const canvas = new fabric.Canvas("canvas", {
        backgroundColor: "white",
        selection: false,
    });

    // Keep a reference of slots
    const slots = [
        { left: 20, top: 20, width: 870, height: 1180 },
        { left: 915, top: 20, width: 870, height: 1180 },
        { left: 1810, top: 20, width: 870, height: 1180 },
        { left: 2705, top: 20, width: 870, height: 1180 },
        { left: 20, top: 1225, width: 870, height: 1180 },
        { left: 915, top: 1225, width: 870, height: 1180 },
        { left: 1810, top: 1225, width: 870, height: 1180 },
        { left: 2705, top: 1225, width: 870, height: 1180 },
    ];

    const templateSlots = {//ajoute des colomns
        "default": [
            { left: 20, top: 20, width: 870, height: 1180 },
            { left: 915, top: 20, width: 870, height: 1180 },
            { left: 1810, top: 20, width: 870, height: 1180 },
            { left: 2705, top: 20, width: 870, height: 1180 },
            { left: 20, top: 1225, width: 870, height: 1180 },
            { left: 915, top: 1225, width: 870, height: 1180 },
            { left: 1810, top: 1225, width: 870, height: 1180 },
            { left: 2705, top: 1225, width: 870, height: 1180 },
        ],

        // Same layout as default, just "portrait/paysage" depends on the photo
        "2xPaysage": [
            { left: 20, top: 20, width: 870, height: 1180 },
            { left: 915, top: 20, width: 870, height: 1180 },
            { left: 1810, top: 20, width: 870, height: 1180 },
            { left: 2705, top: 20, width: 870, height: 1180 },
            { left: 20, top: 1225, width: 870, height: 1180 },
            { left: 915, top: 1225, width: 870, height: 1180 },
            { left: 1810, top: 1225, width: 870, height: 1180 },
            { left: 2705, top: 1225, width: 870, height: 1180 },
        ],

        "2xPortrait": [
            { left: 20, top: 20, width: 870, height: 1180 },
            { left: 915, top: 20, width: 870, height: 1180 },
            { left: 1810, top: 20, width: 870, height: 1180 },
            { left: 2705, top: 20, width: 870, height: 1180 },
            { left: 20, top: 1225, width: 870, height: 1180 },
            { left: 915, top: 1225, width: 870, height: 1180 },
            { left: 1810, top: 1225, width: 870, height: 1180 },
            { left: 2705, top: 1225, width: 870, height: 1180 },
        ],

        "10x15Paysage": [
            { left: 20, top: 20, width: 1700, height: 1150 },   // Slot 1
            { left: 1810, top: 20, width: 1700, height: 1150 }, // Slot 2
            { left: 20, top: 1225, width: 1700, height: 1150 }, // Slot 3
            { left: 1810, top: 1225, width: 1700, height: 1150 } // Slot 4
        ]
    };

    // Canvas "logical" size (before CSS scaling)
    canvas.setWidth(3700);
    canvas.setHeight(2500);

    // Add slot rectangles + labels
    slots.forEach((slot, i) => {
        const rect = new fabric.Rect({
            left: slot.left,
            top: slot.top,
            width: slot.width,
            height: slot.height,
            fill: "white",
            stroke: "gray",
            strokeWidth: 5,
            selectable: false,
        });
        canvas.add(rect);
    });

    const formatSelect = document.getElementById("format");

    // Build initial format
    buildTemplate(formatSelect.value);
    
    // Update when changed
    formatSelect.addEventListener("change", (e) => {
        buildTemplate(e.target.value);
    });

    // Optional: keep responsive scaling on window resize
    function resizeCanvas() {
        const wrapper = document.querySelector(".canvas-wrapper");
        const scale = wrapper.clientWidth / 3600; // base width
        canvas.setZoom(scale);
        canvas.setDimensions({ width: wrapper.clientWidth, height: 2500 * scale });
        canvas.renderAll();
    }

    function buildTemplate(formatName) {
        currentTemplate = formatName;
        // Clear old content
        canvas.clear();

        const slots = templateSlots[formatName] || [];
        slots.forEach((slot, i) => {
            const rect = new fabric.Rect({
                left: slot.left,
                top: slot.top,
                width: slot.width,
                height: slot.height,
                fill: "white",
                stroke: "gray",
                strokeWidth: 5,
                selectable: false,
            });
            canvas.add(rect);
        });

        canvas.renderAll();
    }

    const readerAdd = new FileReader()

    const imgAdded = ()=>{
        const file = inputFile.files[0]
        readerAdd.readAsDataURL(file)
    }

    const inputFile = document.getElementById('add_image');
    inputFile.addEventListener('change', imgAdded)
    let currentFile = null

    readerAdd.addEventListener('load',()=>{
        console.log(readerAdd.result)
        fabric.Image.fromURL(readerAdd.result, img =>{
            currentFile = img
            canvas.add(img)
            canvas.renderAll()
        })
    })



    const readerUpload = new FileReader()

    const imgUploaded = ()=>{
        const file = upload.files[0]
        readerUpload.readAsDataURL(file)
    }

    const upload = document.getElementById('uploadBtn');
    upload.addEventListener('click', ()=>{
        const container = document.querySelector('.Images');
        photoDisplay.classList.remove('open');
        photoDisplay.classList.add('close');
        if (container.display.style === 'block'){
            container.display.style = 'none';
        }
    })
    upload.addEventListener('change',imgUploaded)

    readerUpload.addEventListener('load', () => {
        let currentTemplate = formatSelect.value;
        const slots = templateSlots[currentTemplate] || templateSlots["default"];

        slots.forEach((slot) => {
            if (currentTemplate === '2xPortrait') {
                fabric.Image.fromURL(readerUpload.result, img0 => {
                    // rotate 270° around center
                    img0.set({ originX: "center", originY: "center" });
                    img0.rotate(270);

                    // get rotated bounding box
                    const bounds = img0.getBoundingRect();

                    // scale so it fits (contain, no crop)
                    const scaleX = slot.width / bounds.width;
                    const scaleY = slot.height / bounds.height;
                    const scale = Math.max(scaleX, scaleY);

                    img0.scale(scale);

                    // position centered inside slot
                    const offsetX = slot.left + slot.width / 2;
                    const offsetY = slot.top + slot.height / 2;

                    img0.set({
                        left: offsetX,
                        top: offsetY,
                        selectable: false,
                        evented: false,
                    });

                    // clip to slot
                    img0.clipPath = new fabric.Rect({
                        left: slot.left,
                        top: slot.top,
                        width: slot.width,
                        height: slot.height,
                        absolutePositioned: true,
                    });

                    canvas.add(img0);
                    canvas.renderAll();
                });
            } else {
                fabric.Image.fromURL(readerUpload.result, img0 => {
                    // contain inside slot
                    const scaleX = slot.width / img0.width;
                    const scaleY = slot.height / img0.height;
                    const scale = Math.max(scaleX, scaleY);

                    img0.scale(scale);

                    // position centered inside slot
                    const offsetX = slot.left + (slot.width - img0.width * scale) / 2;
                    const offsetY = slot.top + (slot.height - img0.height * scale) / 2;

                    img0.set({
                        left: offsetX,
                        top: offsetY,
                        selectable: false,
                        evented: false,
                    });

                    // clip to slot
                    img0.clipPath = new fabric.Rect({
                        left: slot.left,
                        top: slot.top,
                        width: slot.width,
                        height: slot.height,
                        absolutePositioned: true,
                    });

                    canvas.add(img0);
                    canvas.renderAll();
                });
            }
        });
    });



    window.addEventListener("resize", resizeCanvas);
    resizeCanvas();
});
function printImage(photoId, filename) {
    fetch(`/print/${photoId}/${filename}`, {
        method: 'POST'
    })
    .then(response => response.text())
    .then(data => {
        alert(data);
    })
    .catch(error => {
        console.error('Error:', error);
    });
}
function delete_alert(){
    alert("Vous venez de supprimer cette config")
}
setPredefinedSlotBackgrounds()