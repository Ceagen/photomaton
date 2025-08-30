document.addEventListener('DOMContentLoaded', () => {
    btn_Print = document.getElementById('imprimer')
    document.querySelectorAll('.img-photo').forEach(image => {
        image.addEventListener('click', () => {
            image.classList.toggle('open');
            document.body.style.overflow = image.classList.contains('open') ? 'hidden' : '';
        });
    });

    /*document.getElementById('formEdit_config').addEventListener('submit', function(event) {
        const fields = [
            { id: "bDefault", name: "Default Option" },
            { id: "Bkpimg", name: "Backup Image" },
            { id: "BkpPath", name: "Backup Path" },
            { id: "dtDebut", name: "Start Date" },
            { id: "dtFin", name: "End Date" },
            { id: "nbPOSES", name: "Number of Poses" },
            { id: "IA", name: "AI Setting" },
            { id: "bChoixDesign", name: "Design Choice" },
            { id: "NomConfig", name: "Configuration Name" }
        ];

        for (const field of fields) {
            const value = document.getElementById(field.id).value.trim();
            
            switch (true) {
            case value === "":
                alert(`${field.name} cannot be empty!`);
                event.preventDefault()
                return false;
            // Add more cases for other validations if needed
            // case !isValidFormat(value):
            //   alert(`${field.name} has an invalid format!`);
            //   return false;
            }
        }

        console.log("All inputs are valid");
        return true;
     })*/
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

    /*const ajout = document.querySelector('#ajout')
    const mod = document.querySelector('#mod')
    const supp = document.querySelector('#supp')
    const idDesign = document.querySelector('.idDesign')
    idDesign.style.display = "none";

    ajout.addEventListener("change", () =>{
        if (ajout.checked) {
        idDesign.style.display = "flex"
        mod.checked = false
        supp.checked = false
    }else{
        idDesign.style.display = "none"
    }
    })
    mod.addEventListener("change", () =>{
        if (mod.checked) {
        idDesign.style.display = "flex"
        ajout.checked = false
        supp.checked = false
    }else{
        idDesign.style.display = "none"
    }
    })
    supp.addEventListener("change", () =>{
        if (supp.checked) {
        idDesign.style.display = "none"
        ajout.checked = false
        mod.checked = false
    }
    })*/

//document.querySelectorAll('.layer-table').forEach(td => {
//    const container = document.querySelector('.container'); // selects the div
//    const configId = container.dataset.configId;  // reads data-config-id attribute as a string
//    td.addEventListener('click', () => {
//        if (td.querySelector('input')) return;  // Already editing//
//        const currentText = td.textContent.trim();//
//        const input = document.createElement('input');
//        input.type = 'text';
//        input.value = currentText;
//        input.style.width = '100%';//
//        td.textContent = '';
//        td.appendChild(input);
//        input.focus();//
//        // Save changes and remove input, replace with new text
//        function save() {
//          const newValue = input.value;
//            td.textContent = newValue;//
//            const row = td.parentElement; // Get the parent <tr> of the current <td>
//            const rowId = row.dataset.id; // Get the row ID from the data-id attribute//
//            // Read values from all relevant columns
//            const imagePath = row.children[0].textContent.trim();
//            const posX = row.children[1].textContent.trim();
//            const posY = row.children[2].textContent.trim();
//            const idDesign = row.children[3].textContent.trim();//
//            // Send updated values to the server
//            fetch(`/${configId}/edit_configuration`, {
//                method: 'POST',
//                headers: {
//                'Content-Type': 'application/json'
//                },
//                body: JSON.stringify({
//                id: rowId,
//                imagePath: imagePath,
//                posX: posX,
//                posY: posY,
//                idDesign: idDesign
//                })
//            })
//            .then(res => res.json())
//            .then(data => {
//                if (data.success) {
//                console.log("Update successful");
//                } else {
//                console.error("Update failed:", data.error);
//                }
//            });
//        }//
//        // Cancel editing and revert to original text
//        /*function cancel() {
//        td.textContent = currentText;
//        }*///
//        input.addEventListener('focus', () => {
//        //save();
//        td.textContent = input.value; 
//        });//
//        /*input.addEventListener('keydown', e => {
//        if (e.key === 'Enter') {
//            e.preventDefault();
//            save();
//            input.blur();  // Close keyboard on mobile after save
//        }
//        else if (e.key === 'Escape') {
//            // Optional: cancel edit on desktop Escape
//            cancel();
//            input.blur();
//        }
//        });*/
//    });
//});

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
        photoDisplay.classList.toggle('open')
    })

    document.getElementById('serverBtn').addEventListener('click', (e) => {
        e.preventDefault(); // stop form submit on button click
        fetch('/list_images')
            .then(res => res.json())
            .then(images => {
                const container = document.querySelector('.Images'); // matches your HTML
                container.innerHTML = ''; // reset
                container.style.display = 'block';
                images.forEach(img => {
                    const el = document.createElement('img');
                    el.src = '/base/assets/' + img; // fixed path
                    el.style.width = '100px';
                    el.style.margin = '5px';
                    el.style.cursor = 'pointer';
                    el.onclick = () => {
                        // Save selected file name in hidden input
                        document.getElementById("selectedImage").value = img;
                        let selected = [];

                        el.onclick = () => {
                            if (selected.includes(img)) {
                                // Unselect
                                selected = selected.filter(i => 4 !== img);
                                el.style.border = ""; 
                            } else {
                                // Select
                                selected.push(img);
                                el.style.border = "3px solid blue"; // highlight
                            }
                            document.getElementById("selectedImage").value = JSON.stringify(selected);
                        };
                    };
                    container.appendChild(el);
                });
            });
    });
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