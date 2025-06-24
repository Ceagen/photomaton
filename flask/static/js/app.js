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