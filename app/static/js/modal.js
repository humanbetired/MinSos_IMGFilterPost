function openEditModal(postId, currentCaption) {
    const modal = document.getElementById('editModal');
    document.getElementById('modalPostId').value = postId;
    document.getElementById('modalCaption').value = currentCaption;
    modal.classList.remove('hidden');
    modal.classList.add('flex'); 
}


function closeEditModal() {
    const modal = document.getElementById('editModal');
    modal.classList.add('hidden');
    modal.classList.remove('flex');
}


function openUploadModal() {
    document.getElementById('uploadModal').classList.remove('hidden');
}

function closeUploadModal() {
    document.getElementById('uploadModal').classList.add('hidden');
}

function toggleUserMenu() {
    const menu = document.getElementById('userMenu');
    if (menu) menu.classList.toggle('hidden');
}

function initDropdownHandlers() {
    document.addEventListener('click', function (event) {
        const userMenu = document.getElementById('userMenu');
        if (userMenu && !event.target.closest('#userMenu') && !event.target.closest('[onclick="toggleUserMenu()"]')) {
            userMenu.classList.add('hidden');
        }

        const optionButtons = document.querySelectorAll('[onclick^="toggleOptions"]');
        optionButtons.forEach(button => {
            const postId = button.getAttribute('onclick').match(/'([^']+)'/)[1];
            const optionsMenu = document.getElementById(`post-options-${postId}`);
            if (optionsMenu && !event.target.closest(`#post-options-${postId}`) && event.target !== button) {
                optionsMenu.classList.add('hidden');
            }
        });
    });
}
