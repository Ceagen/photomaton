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
        if(document.getElementById('DefautTemplate').checked){
            document.getElementById('dates').style.display = 'none'
            document.getElementById('dates1').style.display = 'none'
        }else{
            document.getElementById('dates').style.display = 'flex'
            document.getElementById('dates1').style.display = 'flex'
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
                            console.log('test')
                            canvas.setBackgroundImage(bg, canvas.renderAll.bind(canvas), {
                                originX: 'center',
                                originY: 'center',
                                left: canvas.width / 2,
                                top: canvas.height / 2,
                            });
                        });
                    };
                    container.appendChild(el);
                });
            });
        
        photoDisplay.classList.remove('open');
        photoDisplay.classList.add('close');
    });

    const readerUpload = new FileReader();
    const upload = document.getElementById('uploadBtn');
    let currentBackground = null; // Keep track of current background image

    // When file is selected
    upload.addEventListener('change', () => {
      const file = upload.files[0];
      if (file) readerUpload.readAsDataURL(file);
      photoDisplay.classList.remove('open');
      photoDisplay.classList.add('close');
    });

    readerUpload.addEventListener('load', () => {
      fabric.Image.fromURL(readerUpload.result, (bg) => {
        // Remove any previous background
        if (currentBackground) {
          canvas.setBackgroundImage(null);
          currentBackground = null;
        }
      
        //Always use the logical canvas size (not the zoomed one)
        const cw = 3700; // base logical width
        const ch = 2500; // base logical height
        const iw = bg.width;
        const ih = bg.height;
      
        //Scale proportionally to cover the canvas (no distortion)
        const scale = Math.max(cw / iw, ch / ih);
      
        bg.set({
          scaleX: scale,
          scaleY: scale,
          originX: 'center',
          originY: 'center',
          left: cw / 2,
          top: ch / 2,
          selectable: false,
          evented: false,
        });
      
        //Use Fabric's background setter properly
        canvas.setBackgroundImage(bg, canvas.renderAll.bind(canvas), {
          originX: 'center',
          originY: 'center',
          left: cw / 2,
          top: ch / 2,
          scaleX: bg.scaleX,
          scaleY: bg.scaleY,
        });
      
        currentBackground = bg;
      
        //Ensure it re-renders correctly after resizeCanvas runs
        setTimeout(() => canvas.requestRenderAll(), 100);
      });
    });

    // Reset upload input so you can re-upload the same file again
    upload.addEventListener('click', (e) => {
      e.target.value = ''; // allow reselecting same file
    });


    // --- Fabric.js setup ---
    const canvas = new fabric.Canvas("canvas", {
        //backgroundColor: "white",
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
            isSlot: true,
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
        const scale = wrapper.clientWidth / 3700; // base width
        canvas.setZoom(scale);
        canvas.setDimensions({ width: wrapper.clientWidth, height: 2500 * scale });
        canvas.renderAll();
    }

    function buildTemplate(formatName) {
        currentTemplate = formatName;
        canvas.clear();
    
        const slots = templateSlots[formatName] || [];
    
        slots.forEach((slot, index) => {
            // draw slot rectangle first
            const rect = new fabric.Rect({
                left: slot.left + 40,
                top: slot.top + 40,
                width: slot.width,
                height: slot.height,
                fill: "white",
                stroke: "gray",
                strokeWidth: 5,
                selectable: false,
            });
            canvas.add(rect);
        
            // then load background image
            let imgPath;
            if (index < 4) {
                imgPath = `/base/captures/${formatName}/${index}.jpg`;
            } else {
                const bisIndex = index - 4;
                imgPath = `/base/captures/${formatName}/${bisIndex}_bis.jpg`;
            }
        
            console.log("Loading slot", index, "->", imgPath);
        
            fabric.Image.fromURL(imgPath, function (img) {
                if (formatName === "2xPaysage") {
                    img.set({ originX: "center", originY: "center" });
                    img.rotate(270);
                }
            
                const bounds = img.getBoundingRect();
                const scaleX = slot.width / bounds.width;
                const scaleY = slot.height / bounds.height;
                const scale = Math.max(scaleX, scaleY);
                img.scale(scale);

                img.set({
                    left: slot.left + slot.width / 2 + 40,
                    top: slot.top + slot.height / 2 + 40,
                    originX: "center",
                    originY: "center",
                    selectable: false,
                    evented: false,
                    isSlotImage: true,
                });
            
                img.clipPath = new fabric.Rect({
                    left: slot.left + 40,
                    top: slot.top + 40,
                    width: slot.width,
                    height: slot.height,
                    absolutePositioned: true,
                });
            
                canvas.add(img);
                //canvas.sendToBack(img);
                canvas.renderAll();
            }, { crossOrigin: 'anonymous' });
        });
    }
    
    // === Common elements ===
    const pos_X = document.getElementById('pos_X');
    const pos_Y = document.getElementById('pos_Y');
    const pos_X2 = document.getElementById('pos_X2');
    const pos_Y2 = document.getElementById('pos_Y2');

    // 🟩 New: size inputs
    const size_1 = document.getElementById("size_1");
    const size_2 = document.getElementById("size_2");

    const inputFile = document.getElementById('add_image');
    const addImage2 = document.getElementById('add_image2');

    let currentFile = null;   // First image object
    let currentFile2 = null;  // Second image object
    let firstImageData = null; // Base64 of first image

    // store original sizes
    let originalSize1 = { width: 0, height: 0 };
    let originalSize2 = { width: 0, height: 0 };

    // === File reader for the first image ===
    const readerAdd = new FileReader();

    inputFile.addEventListener('change', () => {
      const file = inputFile.files[0];
      if (file) readerAdd.readAsDataURL(file);
    });

    readerAdd.addEventListener("load", () => {
      firstImageData = readerAdd.result;
    
      fabric.Image.fromURL(firstImageData, (img) => {
        currentFile = img;

        // Save original size
        originalSize1.width = img.width;
        originalSize1.height = img.height;
        img.set({
          left: 0,
          top: 0,
          selectable: true,
          evented: true,
          scaleX: 1,
          scaleY: 1,
        });

        canvas.add(img);
        canvas.requestRenderAll();
        pos_X.value = img.left;
        pos_Y.value = img.top;
        size_1.value = 100;
      });
    });

    // === Add same image again using add_image2 ===
    addImage2.addEventListener("click", (e) => {
      e.preventDefault();
      if (!firstImageData) {
        alert("Please upload the first image first!");
        return;
      }
      fabric.Image.fromURL(firstImageData, (img) => {
        currentFile2 = img;
        // Save original size
        originalSize2.width = img.width;
        originalSize2.height = img.height;
        img.set({
          left: (currentFile ? currentFile.left + 100 : 100),
          top: (currentFile ? currentFile.top + 100 : 100),
          selectable: true,
          evented: true,
          scaleX: 1,
          scaleY: 1,
        });
        canvas.add(img);
        canvas.requestRenderAll();
        pos_X2.value = img.left;
        pos_Y2.value = img.top;
        size_2.value = 100;
      });
    });

    // === Size control for image 1 ===
    size_1.addEventListener("input", () => {
      if (currentFile) {
        const scale = (parseFloat(size_1.value) || 100) / 100;
        currentFile.scaleX = scale;
        currentFile.scaleY = scale;
        canvas.requestRenderAll();
      }
    });
    // === Size control for image 2 ===
    size_2.addEventListener("input", () => {
      if (currentFile2) {
        const scale = (parseFloat(size_2.value) || 100) / 100;
        currentFile2.scaleX = scale;
        currentFile2.scaleY = scale;
        canvas.requestRenderAll();
      }
    });

    // === Position Controls for Image 1 ===
    pos_X.addEventListener('input', () => {
      if (currentFile) {
        currentFile.set({ left: parseInt(pos_X.value) || 0 });
        canvas.requestRenderAll();
      }
    });

    pos_Y.addEventListener('input', () => {
      if (currentFile) {
        currentFile.set({ top: parseInt(pos_Y.value) || 0 });
        canvas.requestRenderAll();
      }
    });

    // === Position Controls for Image 2 ===
    pos_X2.addEventListener('input', () => {
      if (currentFile2) {
        currentFile2.set({ left: parseInt(pos_X2.value) || 0 });
        canvas.requestRenderAll();
      }
    });

    pos_Y2.addEventListener('input', () => {
      if (currentFile2) {
        currentFile2.set({ top: parseInt(pos_Y2.value) || 0 });
        canvas.requestRenderAll();
      }
    });

    // === Update X/Y and Size when moving or scaling ===
    canvas.on("object:modified", (e) => {
      const obj = e.target;

      if (obj === currentFile) {
        pos_X.value = Math.round(obj.left);
        pos_Y.value = Math.round(obj.top);

        const percent = Math.round(obj.scaleX * 100);
        size_1.value = percent;
      }

      if (obj === currentFile2) {
        pos_X2.value = Math.round(obj.left);
        pos_Y2.value = Math.round(obj.top);

        const percent = Math.round(obj.scaleX * 100);
        size_2.value = percent;
      }
    });


    // === Update X/Y when an image moves ===
    canvas.on('object:moving', (e) => {
      if (e.target === currentFile) {
        pos_X.value = Math.round(currentFile.left);
        pos_Y.value = Math.round(currentFile.top);
      }
      if (e.target === currentFile2) {
        pos_X2.value = Math.round(currentFile2.left);
        pos_Y2.value = Math.round(currentFile2.top);
      }
    });

    document.getElementById('delete_image').addEventListener('mouseover', ()=>{
        document.getElementById('signalText').style.display = 'flex'
        document.getElementById('signalParagraphe').style.color = 'red'
    })

    document.getElementById('delete_image').addEventListener('mouseout', ()=>{
        document.getElementById('signalText').style.display = 'none'
    })

    document.getElementById('delete_image').addEventListener('click', (e) => {
        e.preventDefault();
        canvas.getObjects().forEach((o)=>{
            if(!o.isSlot && !o.isSlotImage){
                canvas.remove(o)
            }
        })

        // Reset references and inputs
        currentFile = null;
        currentFile2 = null;
        
        pos_X.value = '';
        pos_Y.value = '';
        pos_X2.value = '';
        pos_Y2.value = '';
        size_1.value = '';
        size_2.value = '';
        inputFile.value = ''; // allow reuploading same image
        upload.value = '';    // allow reuploading same background

        inputFile.value = '';

        canvas.setBackgroundImage(null, canvas.renderAll.bind(canvas));
        
        canvas.requestRenderAll();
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