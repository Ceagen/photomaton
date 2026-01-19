let selectedBackgroundImage = null
<<<<<<< HEAD
=======
const imageControls = [];
let deletedLayerIds = [];
>>>>>>> 3dbf1a7b0552a7a7ef9622eecedf4fe8482d22df
document.addEventListener('DOMContentLoaded', ()=>{
  const selectPhotoOption = document.querySelector(".selectPhotoButton")
  const photoDisplay = document.querySelector(".selection_photo_display")

  selectPhotoOption.addEventListener('click', ()=>{
      photoDisplay.classList.remove('close');
      photoDisplay.classList.add('open');
  })

  //canvas
  document.getElementById('serverBtn').addEventListener('click', (e) => {
      e.preventDefault(); // prevent form submit
<<<<<<< HEAD
      console.log("BG JUST BEFORE SAVE =", selectedBackgroundImage);
=======
>>>>>>> 3dbf1a7b0552a7a7ef9622eecedf4fe8482d22df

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
                      selectedBackgroundImage = img
                      document.getElementById("selectedImage").value = img;
                  
                      // === SET CANVAS BACKGROUND ===
                      fabric.Image.fromURL(selectedImageUrl, function (bg) {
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
                            isUserLayer: true,
                            selectable: false,
                            evented: false,
<<<<<<< HEAD
=======
                            isFromDB: false,
                            layerId: null,
>>>>>>> 3dbf1a7b0552a7a7ef9622eecedf4fe8482d22df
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
        isUserLayer: true,
        selectable: false,
        evented: false,
<<<<<<< HEAD
=======
        isFromDB: false,
        layerId: null,
>>>>>>> 3dbf1a7b0552a7a7ef9622eecedf4fe8482d22df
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
<<<<<<< HEAD
=======
              isSlotElement: true,
>>>>>>> 3dbf1a7b0552a7a7ef9622eecedf4fe8482d22df
          });
          canvas.add(rect);
      
          // then load background image
          let imgPath;
          if (index < 4) {
              imgPath = `/base/assets/${formatName}/${index}.jpg`;
          } else {
              const bisIndex = index - 4;
              imgPath = `/base/assets/${formatName}/${bisIndex}_Bis.jpg`;
          }
      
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
<<<<<<< HEAD
=======
                  isSlotElement: true,
>>>>>>> 3dbf1a7b0552a7a7ef9622eecedf4fe8482d22df
              });
          
              img.clipPath = new fabric.Rect({
                  left: slot.left + 40,
                  top: slot.top + 40,
                  width: slot.width,
                  height: slot.height,
<<<<<<< HEAD
=======
                  selectable: false,
                  evented: false,
>>>>>>> 3dbf1a7b0552a7a7ef9622eecedf4fe8482d22df
                  absolutePositioned: true,
              });
          
              canvas.add(img);
<<<<<<< HEAD
              //canvas.sendToBack(img);
=======
              setTimeout(normalizeZOrder, 100);
>>>>>>> 3dbf1a7b0552a7a7ef9622eecedf4fe8482d22df
              canvas.renderAll();
          }, { crossOrigin: 'anonymous' });
      });
  }
  
  // === Common elements ===
  const pos_X = document.getElementById('pos_X');
  const pos_Y = document.getElementById('pos_Y');

  // 🟩 New: size inputs
  const size_1 = document.getElementById("size_1");

  const inputFile = document.getElementById('add_image');
  const controller = document.getElementById('controller');

  let currentFile = null;
  let firstImageData = null;
  let originalSize1 = { width: 0, height: 0 };
  let imageControls = []; // store link between image and its controls

  inputFile.addEventListener('change', () => {
    const files = inputFile.files;

    for (const file of files) {
      const readerAdd = new FileReader();

      readerAdd.onload = () => {
        const imgData = readerAdd.result;

        fabric.Image.fromURL(imgData, (img) => {
          currentFile = img;

          // Save original size
          originalSize1.width = img.width;
          originalSize1.height = img.height;

          img.set({
            left: 0,
            top: 0,
            selectable: true,
            evented: true,
            isUserLayer: true,
            scaleX: 1,
            scaleY: 1,
<<<<<<< HEAD
=======
            isFromDB: false,
            layerId: null,
>>>>>>> 3dbf1a7b0552a7a7ef9622eecedf4fe8482d22df
          });

          canvas.add(img);
          canvas.requestRenderAll();

          // Attach to existing or new controls
          linkImageControls(img);
        });
      };

      readerAdd.readAsDataURL(file);
    }

    // allow reselection of same image
    inputFile.value = "";
  });

<<<<<<< HEAD
  function linkImageControls(img) {
    let controlGroup;

    //If it's the first image, use the default inputs already in the DOM
    if (imageControls.length === 0) {
      controlGroup = {
        x: document.getElementById('pos_X'),
        y: document.getElementById('pos_Y'),
        size: document.getElementById('size_1')
      };
    } else {
      //For other images, create new inputs dynamically
      const wrapper = document.createElement('div');
      wrapper.classList.add('d-flex', 'flex-wrap', 'gap-2', 'align-items-center', 'justify-content-center');

      wrapper.innerHTML = `
        <label>X:</label>
        <input type="number" class="form-control w-auto pos_X" size="10">
        <label>Y:</label>
        <input type="number" class="form-control w-auto pos_Y" size="10">
        <label>Size:</label>
        <input type="number" class="form-control w-auto size" size="10">%
        <button class="btn btn-danger btn-sm remove-img">✖</button>
      `;

      controller.parentNode.insertBefore(wrapper, controller.nextSibling);

      controlGroup = {
        wrapper,
        x: wrapper.querySelector('.pos_X'),
        y: wrapper.querySelector('.pos_Y'),
        size: wrapper.querySelector('.size'),
        removeBtn: wrapper.querySelector('.remove-img')
      };

      //Delete this image + its controls
      controlGroup.removeBtn.addEventListener('click', () => {
        canvas.remove(img);
        wrapper.remove();
        imageControls = imageControls.filter(c => c !== controlGroup);
        canvas.requestRenderAll();
      });
    }

    // set initial values
    controlGroup.x.value = Math.round(img.left);
    controlGroup.y.value = Math.round(img.top);
    controlGroup.size.value = 100;

    // store link
    imageControls.push(controlGroup);

    // === Input to Image ===
    controlGroup.x.addEventListener('input', () => {
      img.set({ left: parseInt(controlGroup.x.value) || 0 });
      canvas.requestRenderAll();
    });

    controlGroup.y.addEventListener('input', () => {
      img.set({ top: parseInt(controlGroup.y.value) || 0 });
      canvas.requestRenderAll();
    });

    controlGroup.size.addEventListener('input', () => {
      const scale = (parseFloat(controlGroup.size.value) || 100) / 100;
      img.scaleX = scale;
      img.scaleY = scale;
      canvas.requestRenderAll();
    });

    // === Image to Input ===
    img.on('modified', () => {
      controlGroup.x.value = Math.round(img.left);
      controlGroup.y.value = Math.round(img.top);
      controlGroup.size.value = Math.round(img.scaleX * 100);
    });

    img.on('moving', () => {
      controlGroup.x.value = Math.round(img.left);
      controlGroup.y.value = Math.round(img.top);
    });
  }
=======
function linkImageControls(img, layerData = null) {
  let controlGroup;

  // === FIRST IMAGE ===
  if (layerData?.isFirst) {
    controlGroup = {
      wrapper: controller,
      x: document.getElementById('pos_X'),
      y: document.getElementById('pos_Y'),
      size: document.getElementById('size_1'),
      removeBtn: document.getElementById('remove_first'),
      layerId: img.layerId
    };

    controlGroup.removeBtn.classList.remove('d-none');

    controlGroup.removeBtn.onclick = () => {
      canvas.remove(img);
      controlGroup.removeBtn.classList.add('d-none');
      imageControls.splice(0, 1);
      canvas.requestRenderAll();
    };
  } 
  // === OTHER IMAGES ===
  else {
    const wrapper = document.createElement('div');
    wrapper.className = 'd-flex flex-wrap gap-2 align-items-center justify-content-center';

    wrapper.innerHTML = `
      <label>X:</label>
      <input type="number" class="form-control w-auto pos_X">
      <label>Y:</label>
      <input type="number" class="form-control w-auto pos_Y">
      <label>Size:</label>
      <input type="number" class="form-control w-auto size">%
      <button class="btn btn-danger btn-sm remove-img">✖</button>
    `;

    controller.parentNode.insertBefore(wrapper, controller.nextSibling);

    controlGroup = {
      wrapper,
      x: wrapper.querySelector('.pos_X'),
      y: wrapper.querySelector('.pos_Y'),
      size: wrapper.querySelector('.size'),
      removeBtn: wrapper.querySelector('.remove-img'),
      layerId: img.layerId
    };

    controlGroup.removeBtn.onclick = () => {
      canvas.remove(img);
      wrapper.remove();
      imageControls.splice(imageControls.indexOf(controlGroup), 1);
      canvas.requestRenderAll();
    };
  }

  // === INITIAL VALUES (FROM DB) ===
  populateInputs(controlGroup, img, layerData);

  // === INPUT → IMAGE ===
  controlGroup.x.oninput = () => {
    img.set({ left: +controlGroup.x.value || 0 });
    canvas.requestRenderAll();
  };

  controlGroup.y.oninput = () => {
    img.set({ top: +controlGroup.y.value || 0 });
    canvas.requestRenderAll();
  };

  controlGroup.size.oninput = () => {
    const scale = (+controlGroup.size.value || 100) / 100;
    img.set({ scaleX: scale, scaleY: scale });
    img.setCoords();
    canvas.requestRenderAll();
  };

  // === IMAGE → INPUT (bind ONCE, immediately) ===
  img.on('moving', () => {
    controlGroup.x.value = Math.round(img.left);
    controlGroup.y.value = Math.round(img.top);
  });

  img.on('scaling', () => {
    controlGroup.size.value = Math.round(img.scaleX * 100);
  });

  imageControls.push(controlGroup);
}
>>>>>>> 3dbf1a7b0552a7a7ef9622eecedf4fe8482d22df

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

      // Remove all dynamically created control groups (but not the default)
      imageControls.forEach(control => {
        // If it's a dynamic group (has a wrapper), remove it
        if (control.wrapper) {
          control.wrapper.remove();
        }
      });
  
      // Reset the array but keep the first one (the default input set)
      imageControls = imageControls.filter(c => !c.wrapper);

      //Reset references and input values for the first image
      currentFile = null;
      pos_X.value = '';
      pos_Y.value = '';
      size_1.value = '';
          
      //Reset file inputs and background
      inputFile.value = ''; // allow reuploading same image
      upload.value = '';    // allow reuploading same background

      imageControls = []

      canvas.setBackgroundImage(null, canvas.renderAll.bind(canvas));
      
      canvas.requestRenderAll();
  });

  canvas.on("mouse:over", function(e) {
    if (e.target && e.target.type === "image") {
      canvas.hoverCursor = "grab";
    }
  });
  
  canvas.on("mouse:out", function(e) {
    canvas.hoverCursor = "default";
  });

<<<<<<< HEAD
  window.addEventListener("resize", resizeCanvas);
  resizeCanvas();

  saveTemplate = document.getElementById('saveTemplate')
  saveTemplate.addEventListener('click', (e)=>{
    saveCanvasLayers()
    //e.preventDefault()
  })
=======
  if (MODE === "edit" && BACKGROUND_BASE64) {

    const cw = 3700;
    const ch = 2500;

    fabric.Image.fromURL(BACKGROUND_BASE64, img => {

      const iw = img.width;
      const ih = img.height;

      // Cover canvas without distortion
      const scale = Math.max(cw / iw, ch / ih);

      canvas.setBackgroundImage(
        img,
        canvas.renderAll.bind(canvas),
        {
          originX: 'center',
          originY: 'center',
          left: cw / 2,
          top: ch / 2,
          scaleX: scale,
          scaleY: scale,
          isFromDB: true,
        }
      );

    });
  }

  if (MODE === "edit") {
    // 🔥 RESET EDITOR STATE
    canvas.clear();
    imageControls.length = 0;

    // Remove dynamically created control groups (keep the first static one)
    document
      .querySelectorAll('.pos_X, .pos_Y, .size')
      .forEach(el => {
        const wrapper = el.closest('.d-flex');
        if (wrapper && wrapper !== controller) {
          wrapper.remove();
        }
      });
    
    // Reset first static inputs
    document.getElementById('pos_X').value = '';
    document.getElementById('pos_Y').value = '';
    document.getElementById('size_1').value = '';
    document.getElementById('remove_first').classList.add('d-none');

    LAYERS.forEach(layer => {
      fabric.Image.fromURL(
        `data:image/png;base64,${layer.image}`,
        img => {

          img.set({
          left: layer.x,
          top: layer.y,
          scaleX: layer.size ? layer.size / 100 : 1,
          scaleY: layer.size ? layer.size / 100 : 1,
          isUserLayer: true,
          layerId: layer.id,
          hasControls: true,
          lockUniScaling: true,
          isFromDB: true,
        });

          canvas.add(img);
          canvas.bringToFront(img);
          canvas.requestRenderAll();

          //THIS IS WHAT YOU WERE MISSING
          linkImageControls(img, {
            posX: layer.x,
            posY: layer.y,
            size: layer.size ?? 100,
            isFirst: index === 0
          });

          normalizeZOrder();
        }
      );
    });
  }

  window.addEventListener("resize", resizeCanvas);
  resizeCanvas();

  document.getElementById('editTemplate').addEventListener('click', e => {

    const payload = {
      design: {
        id: design_id,
        name: document.getElementById('nomDesign').value,
        format: currentTemplate,
        background: currentBackground
      },
    
      layers: imageControls.map(ctrl => ({
        id: ctrl.layerId,              // null for new
        posX: parseInt(ctrl.x.value),
        posY: parseInt(ctrl.y.value),
        size: parseInt(ctrl.size.value),
        isNew: ctrl.layerId == null
      })),
    
      deletedLayers: deletedLayerIds   // array of IDs
    };

    fetch('/update-template', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
  });

  function normalizeZOrder() {
    const slotElements = canvas.getObjects().filter(o => o.isSlotElement);
    const userLayers = canvas.getObjects().filter(o => o.isUserLayer);

    // slots stay above background but below user layers
    slotElements.forEach(o => canvas.sendToBack(o));
    slotElements.forEach(o => canvas.bringForward(o));

    // user layers ALWAYS on top
    userLayers.forEach(o => canvas.bringToFront(o));

    canvas.requestRenderAll();
  }

  function deleteLayer(img) {
    if (img.isFromDB && img.layerId) {
      deletedLayerIds.push(img.layerId);
    }

    canvas.remove(img);
  }

  function populateInputs(controlGroup, img, layerData) {
    console.log(layerData)
    controlGroup.x.value = layerData?.x ?? Math.round(img.left);
    controlGroup.y.value = layerData?.y ?? Math.round(img.top);
    controlGroup.size.value =
      layerData?.size ?? Math.round(img.scaleX * 100);
  }
>>>>>>> 3dbf1a7b0552a7a7ef9622eecedf4fe8482d22df
})