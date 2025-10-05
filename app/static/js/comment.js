function openCommentModal(postId) {
    const modal = document.getElementById("commentModal");
    const list = document.getElementById("modalCommentList");
    const input = document.getElementById("modalCommentInput");
    document.getElementById("commentModalPostId").value = postId;
    document.getElementById("commentParentId").value = '';

    list.innerHTML = '<div class="text-muted">Memuat komentar...</div>';
    input.value = '';
    modal.classList.remove("hidden");
    modal.classList.add("flex");

    fetch(`/get_comments/${postId}`)
        .then(res => res.json())
        .then(data => {
            list.innerHTML = '';
            if (data.comments.length === 0) {
                list.innerHTML = '<div class="text-muted">Belum ada komentar.</div>';
            } else {
                data.comments.forEach(c => {
                    const commentElement = renderCommentTree(c);
                    list.appendChild(commentElement);
                });
            }
        });
}

function closeCommentModal() {
    const modal = document.getElementById("commentModal");
    modal.classList.add("hidden");
    modal.classList.remove("flex");
}

function submitModalComment(e) {
    if (e && e.key && e.key !== "Enter") return;

    const postId = document.getElementById("commentModalPostId").value;
    const input = document.getElementById("modalCommentInput");
    const parentId = document.getElementById("commentParentId").value || null;
    const content = input.value.trim();

    const wordCount = content.trim().split(/\s+/).length;
    if (!content) return;
    if (wordCount > 30) {
        showToast("Komentar tidak boleh lebih dari 30 kata", "error");
        return;
    }

    fetch(`/comment/${postId}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ comment: content, parent_id: parentId })
    })
    .then(res => res.json().then(data => ({ ok: res.ok, data })))
    .then(({ ok, data }) => {
        if (!ok) {
            showToast(data.error || "Terjadi kesalahan saat mengirim komentar", "error");
            return;
        }

        openCommentModal(postId);
        input.value = '';
        document.getElementById("commentParentId").value = '';
    })
    .catch(err => {
        console.error(err);
        showToast("Silahkan masuk ke akun anda", "error");
    });
}


function renderCommentTree(comment, level = 0) {
    const container = document.createElement('div');
    container.id = `comment-${comment.id}`;
    container.className = `p-3 rounded-lg bg-gray-100 dark:bg-gray-700 text-gray-800 dark:text-gray-100 border border-gray-200 dark:border-gray-600 shadow-sm mb-2 animate-fadeInComment`;
    container.style.marginLeft = `${level * 20}px`;

    container.innerHTML = `
        <div class="flex justify-between items-center mb-1">
            <strong class="text-gray-800 dark:text-white">${comment.username}</strong>
            <span class="text-xs text-muted dark:text-gray-400">${comment.created_at}</span>
        </div>
        <p class="text-sm text-gray-700 dark:text-gray-200 mb-2 whitespace-pre-line">${comment.content}</p>
        <div class="flex gap-3 text-sm text-muted dark:text-gray-400">
            <button id="comment-like-btn-${comment.id}" onclick="likeComment(${comment.id})"
                class="flex items-center gap-1 hover:text-red-500">
                <i id="comment-like-icon-${comment.id}" class="${comment.liked ? 'fas text-red-500' : 'far'} fa-heart"></i>
                <span id="comment-like-count-${comment.id}">${comment.like_count || 0}</span>
            </button>
            <button onclick="startReply(${comment.id}, '${comment.username}')" class="hover:text-blue-500">Balas</button>
            ${comment.can_delete ? `<button onclick="deleteComment(${comment.id})" class="hover:text-red-700">Hapus</button>` : ''}
        </div>
    `;

    if (comment.replies && comment.replies.length > 0) {
        const replyContainer = document.createElement('div');
        replyContainer.className = 'mt-2';

        const limit = 1;
        const hiddenReplies = [];

        comment.replies.forEach((reply, index) => {
            const replyElement = renderCommentTree(reply, level + 1);
            if (index < limit) {
                replyContainer.appendChild(replyElement);
            } else {
                replyElement.classList.add('hidden');
                replyContainer.appendChild(replyElement);
                hiddenReplies.push(replyElement);
            }
        });

        if (comment.replies.length > limit) {
            const showMoreBtn = document.createElement('button');
            showMoreBtn.className = 'text-sm text-blue-500 hover:underline mt-1';
            showMoreBtn.textContent = `Tampilkan ${comment.replies.length - limit} balasan lainnya`;

            let expanded = false;
            showMoreBtn.onclick = () => {
                expanded = !expanded;
                hiddenReplies.forEach(el => {
                    el.classList.toggle('hidden', !expanded);
                    if (expanded) {
                        el.classList.add('animate-scaleInReply');
                    }
                });
                showMoreBtn.textContent = expanded ? 'Sembunyikan balasan' : `Tampilkan ${comment.replies.length - limit} balasan lainnya`;
            };            
            replyContainer.appendChild(showMoreBtn);
        }

        container.appendChild(replyContainer);
    }

    return container;
}


function startReply(commentId, username) {
    const input = document.getElementById("modalCommentInput");
    document.getElementById("commentParentId").value = commentId;
    input.value = `@${username} `;
    input.focus();
}

function likeComment(commentId) {
    fetch(`/like_comment/${commentId}`, { method: 'POST' })
        .then(res => res.json())
        .then(data => {
            const icon = document.getElementById(`comment-like-icon-${commentId}`);
            const count = document.getElementById(`comment-like-count-${commentId}`);
            if (!icon || !count) {
                console.warn('Icon or count element not found:', commentId);
                return;
            }

            if (icon.classList.contains('far')) {
                icon.classList.remove('far');
                icon.classList.add('fas', 'text-red-500');
            } else {
                icon.classList.remove('fas', 'text-red-500');
                icon.classList.add('far');
            }
            animateLikeIcon(icon);

            count.textContent = data.likes;
        })
        .catch(err => console.error(err));
}


function deleteComment(commentId) {
    fetch(`/delete_comment/${commentId}`, { method: 'DELETE' })
        .then(res => res.json())
        .then(data => {
            if (data.success) {
                openCommentModal(document.getElementById("commentModalPostId").value);
            } else {
                showToast("Gagal menghapus komentar", "error");
            }
        });
}

function animateLikeIcon(icon) {
    icon.classList.add('animate-like');
    setTimeout(() => icon.classList.remove('animate-like'), 300);
}



