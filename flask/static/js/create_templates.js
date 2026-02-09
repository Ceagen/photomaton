let selectedBackgroundImage = null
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
      ],

      "10x15PaysageNB": [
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
  
  // store previous value
  formatSelect.dataset.previousValue = formatSelect.value;

  formatSelect.addEventListener("focus", (e) => {
    formatSelect.dataset.previousValue = e.target.value;
  });

  formatSelect.addEventListener("change", (e) => {

    const hasContent = canvas.getObjects().some(
      o => !o.isSlot && !o.isSlotImage
    );

    // Ask FIRST
    if (hasContent) {
      const confirmChange = confirm(
        'En changeant le format, si vous aviez déjà un background ou un layer, cette action va tout supprimer. Souhaitez-vous continuer ?'
      );

      if (!confirmChange) {
        e.preventDefault();
        e.stopPropagation();
        e.target.value = formatSelect.dataset.previousValue;
        return;
      }
    }

    // ✅ User confirmed → NOW destroy stuff
    buildTemplate(e.target.value);

    canvas.getObjects().forEach(o => {
      if (!o.isSlot && !o.isSlotImage) {
        canvas.remove(o);
      }
    });

    // reset inputs safely
    document.getElementById("pos_X").value = '';
    document.getElementById("pos_Y").value = '';
    document.getElementById("size-1").value = '';

    canvas.requestRenderAll();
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
          img.fileName = file.name;

          // Save original size
          originalSize1.width = img.width;
          originalSize1.height = img.height;

          img.set({
            originX: 'center',
            originY: 'center',
            left: canvas.getWidth(),
            top: canvas.getHeight(),
            selectable: true,
            evented: true,
            isUserLayer: true,
            lockRotation: true,
            scaleX: 1,
            scaleY: 1,
            angle: 0
          });
          
          img.setCoords();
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

  function linkImageControls(img) {
    let controlGroup;

    //If it's the first image, use the default inputs already in the DOM
    if (imageControls.length === 0) {
      controlGroup = {
        wrapper: controller,
        x: document.getElementById('pos_X'),
        y: document.getElementById('pos_Y'),
        size: document.getElementById('size_1'),
        removeBtn: document.getElementById('remove_first'),
        rotateBtn: document.getElementById('remove_rotate_first'),
        isDynamic: false
      };
    
      // show delete button once an image exists
      controlGroup.removeBtn.classList.remove('d-none');
      controlGroup.rotateBtn.classList.remove('d-none');
    
      controlGroup.removeBtn.onclick = () => {
        canvas.remove(img);
      
        // reset inputs
        controlGroup.x.value = '';
        controlGroup.y.value = '';
        controlGroup.size.value = '';
      
        controlGroup.removeBtn.classList.add('d-none');
        controlGroup.rotateBtn.classList.add('d-none')
      
        imageControls = imageControls.filter(c => c !== controlGroup);
        canvas.requestRenderAll();
      };

      controlGroup.rotateBtn?.addEventListener('click', () => {
        canvas.setActiveObject(img);
        img.rotate((img.angle || 0) + 90);
        img.setCoords();
        canvas.requestRenderAll();
      });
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
        <button type="button" class="btn btn-secondary rotate-img"><i class="fa-solid fa-rotate-right"></i></button>
      `;

      controller.parentNode.insertBefore(wrapper, controller.nextSibling);

      controlGroup = {
        wrapper,
        x: wrapper.querySelector('.pos_X'),
        y: wrapper.querySelector('.pos_Y'),
        size: wrapper.querySelector('.size'),
        removeBtn: wrapper.querySelector('.remove-img'),
        rotateBtn: wrapper.querySelector('.rotate-img'),
        isDynamic: true
      };

      //Delete this image + its controls
      controlGroup.removeBtn.addEventListener('click', () => {
        canvas.remove(img);
        wrapper.remove();
        imageControls = imageControls.filter(c => c !== controlGroup);
        canvas.requestRenderAll();
      });

      controlGroup.rotateBtn.onclick = (e) => {
        e.preventDefault();
        
        // store visual center BEFORE rotation
        const center = img.getCenterPoint();
        
        // rotate
        img.rotate((img.angle || 0) + 90);
        
        // restore visual center
        img.setPositionByOrigin(center, 'center', 'center');
        
        img.setCoords();
        canvas.requestRenderAll();
        
        // update inputs (logical position)
        controlGroup.x.value = Math.round(img.left);
        controlGroup.y.value = Math.round(img.top);
      };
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

  document.getElementById('remove_rotate_first').addEventListener('click', (e)=>{
    e.preventDefault()
  })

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
      imageControls.forEach(ctrl => {
        if (ctrl.isDynamic && ctrl.wrapper) {
          ctrl.wrapper.remove();
        }
      });
  
      // Reset the array but keep the first one (the default input set)
      imageControls = imageControls.filter(c => !c.isDynamic);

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

  window.addEventListener("resize", resizeCanvas);
  resizeCanvas();

  const saveTemplate = document.getElementById('saveTemplate');
  saveTemplate.addEventListener('click', (e) => {
    e.preventDefault(); // stop form submission
    if(document.getElementById('nom').value === ''){
      const element = document.getElementById('nom');
        window.scrollTo({top: 0,behavior: 'smooth'});//makes the scroll animation smooth
        // Show after 2 seconds
        setTimeout(function() {
          document.getElementById('timedElement').style.display = 'block';
          element.style.border = '3px solid rgba(255, 0, 0, 0.5)';

          // Hide after 3 more seconds
          setTimeout(function() {
            document.getElementById('timedElement').style.display = 'none';
            element.style.border = '';

          }, 3000);
        }, 0);
      return
    }

    const layers = canvas.getObjects()
      .filter(obj => obj.isUserLayer)
      .map((obj, i) => ({
        image: obj.toDataURL({ format: 'png' }),
        x: Math.round(obj.left),
        y: Math.round(obj.top),
        width: Math.round(obj.width * obj.scaleX),
        height: Math.round(obj.height * obj.scaleY),
        index: i,
        image_name: obj.fileName
      }));

    // background selection
    let bg = selectedBackgroundImage || null;

    // fetch to unified route
    fetch(`/saveTemplate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        name: document.getElementById('nom').value,
        format: currentTemplate,
        config_id: CONFIG_ID,
        background: bg,
        layers: layers,
      })
    })
    .then(res => res.json())
    .then(data => {
      if (data.success && data.design_id) {
        console.log("Design created with ID:", data.design_id);
        DESIGN_ID = data.design_id;
        window.location.href = `/${CONFIG_ID}/editeur_templates/${data.design_id}`;
      }else{
        alert(data.error)
      }
    })
    .catch(err => console.error(err));
  });
})