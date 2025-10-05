const dropzone = document.getElementById("dropzone");
const dropzoneFile = document.getElementById("dropzone-file");
const imagePreview = document.getElementById("image-preview");
const dropzonePlaceholder = document.getElementById("dropzone-placeholder");

if (dropzone) {
    dropzone.addEventListener("click", () => dropzoneFile.click());
    dropzone.addEventListener("dragover", (e) => {
        e.preventDefault();
        dropzone.classList.add("bg-beige/10");
    });
    dropzone.addEventListener("dragleave", () => dropzone.classList.remove("bg-beige/10"));
    dropzone.addEventListener("drop", (e) => {
        e.preventDefault();
        dropzone.classList.remove("bg-beige/10");
        const file = e.dataTransfer.files[0];
        if (file) {
            dropzoneFile.files = e.dataTransfer.files;
            previewImage(file);
        }
    });

    dropzoneFile.addEventListener("change", () => {
        const file = dropzoneFile.files[0];
        if (file) previewImage(file);
    });

    function previewImage(file) {
        const reader = new FileReader();
        reader.onload = function (e) {
            imagePreview.src = e.target.result;
            imagePreview.classList.remove("hidden");
            dropzonePlaceholder.classList.add("hidden");
        };
        reader.readAsDataURL(file);
    }
}
