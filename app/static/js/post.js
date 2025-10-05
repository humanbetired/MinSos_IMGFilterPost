function likePost(postId) {
    fetch(`/post/like/${postId}`, {
        method: 'POST'
    })
    .then(res => res.json())
    .then(data => {
        const icon = document.getElementById(`like-icon-${postId}`);
        const count = document.getElementById(`like-count-${postId}`);
        const btn = document.getElementById(`like-btn-${postId}`);

        count.textContent = data.likes;

        if (data.liked) {
            icon.classList.remove('far');
            icon.classList.add('fas');
            btn.classList.add('text-red-500');
        } else {
            icon.classList.remove('fas');
            icon.classList.add('far');
            btn.classList.remove('text-red-500');
        }
        animateLikeIcon(icon);
    });
}


function toggleOptions(postId) {
    const menu = document.getElementById(`post-options-${postId}`);
    if (menu) menu.classList.toggle('hidden');
    document.querySelectorAll('[id^="post-options-"]').forEach(m => {
        if (m.id !== `post-options-${postId}`) m.classList.add('hidden');
    });
}

function animateLikeIcon(icon) {
    icon.classList.add('animate-like');
    setTimeout(() => icon.classList.remove('animate-like'), 300);
}
