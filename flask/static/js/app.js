document.addEventListener('DOMContentLoaded', () => {
    btn_Print = document.getElementById('imprimer')
    document.querySelectorAll('.img-photo').forEach(image => {
        image.addEventListener('click', () => {
            image.classList.toggle('open');
            document.body.style.overflow = image.classList.contains('open') ? 'hidden' : '';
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