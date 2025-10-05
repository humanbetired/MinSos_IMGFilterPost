document.addEventListener("DOMContentLoaded", function () {
    initSearch();
    initLazyLoad();
    initDropdownHandlers();
    initFlashToasts();
    initNotifDropdown();
});

// 🌙/☀️ Toggle dark mode
function toggleDarkMode() {
    const html = document.documentElement;
    const icon = document.getElementById('themeIcon');

    if (html.classList.contains('dark')) {
        html.classList.remove('dark');
        localStorage.theme = 'light';
        icon.textContent = '🌙';
    } else {
        html.classList.add('dark');
        localStorage.theme = 'dark';
        icon.textContent = '☀️';
    }
}

// 🌙 Auto set tema saat pertama kali dimuat
window.addEventListener('DOMContentLoaded', () => {
    const html = document.documentElement;
    const icon = document.getElementById('themeIcon');
    if (localStorage.theme === 'dark' || (!localStorage.theme && window.matchMedia('(prefers-color-scheme: dark)').matches)) {
        html.classList.add('dark');
        icon.textContent = '☀️';
    } else {
        html.classList.remove('dark');
        icon.textContent = '🌙';
    }
});

// Toggle untuk caption panjang
function toggleCaption(postId) {
    const preview = document.getElementById(`caption-preview-${postId}`);
    const full = document.getElementById(`caption-full-${postId}`);
    const toggleBtn = document.getElementById(`caption-toggle-${postId}`);

    if (full.classList.contains('hidden')) {
        preview.classList.add('hidden');
        full.classList.remove('hidden');
        toggleBtn.textContent = 'Sembunyikan';
    } else {
        preview.classList.remove('hidden');
        full.classList.add('hidden');
        toggleBtn.textContent = 'Selengkapnya';
    }
}

// 🔔 Notifikasi
let notifExpanded = false;
let allNotifications = [];

function toggleNotifDropdown() {
    const dropdown = document.getElementById('notifDropdown');
    dropdown.classList.toggle('hidden');

    if (!dropdown.classList.contains('hidden')) {
        // Ambil notifikasi
        fetch('/notifikasi/api/notifications')
            .then(res => res.json())
            .then(data => {
                allNotifications = data;
                renderNotifList(data);
            });

        // Tandai notifikasi sebagai dibaca
        fetch('/notifikasi/api/mark_read', { method: 'POST' })
            .then(() => {
                const badge = document.getElementById('notif-badge');
                if (badge) badge.classList.add('hidden');
            });
    }
}


function toggleNotifView() {
    notifExpanded = !notifExpanded;
    renderNotifList(allNotifications);
}

function renderNotifList(data) {
    const list = document.getElementById('notifList');
    const toggleBtn = document.getElementById('toggleNotifBtn');
    list.innerHTML = '';

    const shown = notifExpanded ? data : data.slice(0, 5);
    shown.forEach(n => {
        const item = document.createElement('button');
        item.className = "block w-full text-left bg-gray-100 dark:bg-gray-700 p-2 rounded-lg hover:bg-gray-200 dark:hover:bg-gray-600 transition";
        item.innerHTML = `
            <p class="text-sm">${n.message}</p>
            <small class="text-xs text-muted dark:text-gray-400">${n.created_at}</small>
        `;

        item.onclick = () => {
            const url = new URL(n.url || window.location.href);
            const postId = url.searchParams.get('post_id');
            const commentId = url.hash.replace('#comment-', '');
            if (postId && commentId) {
                openCommentAndScroll(postId, commentId);
            }
        };

        list.appendChild(item);
    });

    toggleBtn.textContent = notifExpanded ? "Sembunyikan" : "Lihat semua";
    toggleBtn.classList.toggle('hidden', data.length <= 5);
}


window.addEventListener("load", () => {
    if (window.location.hash.startsWith("#comment-")) {
        const target = document.querySelector(window.location.hash);
        if (target) {
            setTimeout(() => {
                target.scrollIntoView({ behavior: "smooth", block: "center" });
                target.classList.add('ring', 'ring-primary', 'ring-offset-2');
                setTimeout(() => {
                    target.classList.remove('ring', 'ring-primary', 'ring-offset-2');
                }, 3000);
            }, 600); 
        }
    }
});

window.addEventListener("DOMContentLoaded", () => {
    const hash = window.location.hash;

    if (hash.startsWith("#comment-")) {
        const tryScroll = () => {
            const el = document.querySelector(hash);
            if (el) {
                el.scrollIntoView({ behavior: "smooth", block: "center" });
                el.classList.add('ring', 'ring-primary', 'ring-offset-2');
                setTimeout(() => {
                    el.classList.remove('ring', 'ring-primary', 'ring-offset-2');
                }, 3000);
                return true;
            }
            return false;
        };

        if (!tryScroll()) {
            // Jika belum tersedia, tunggu perubahan DOM
            const observer = new MutationObserver(() => {
                if (tryScroll()) observer.disconnect();
            });

            observer.observe(document.body, { childList: true, subtree: true });
        }
    }
});

function openCommentAndScroll(postId, commentId) {
    openCommentModal(postId); 

    const observer = new MutationObserver(() => {
        const el = document.getElementById(`comment-${commentId}`);
        if (el) {
            el.scrollIntoView({ behavior: "smooth", block: "center" });
            el.classList.add("ring", "ring-primary", "ring-offset-2");

            setTimeout(() => {
                el.classList.remove("ring", "ring-primary", "ring-offset-2");
            }, 3000);
            observer.disconnect();
        }
    });

    observer.observe(document.getElementById("modalCommentList"), {
        childList: true,
        subtree: true,
    });
}


function initNotifDropdown() {
    // Tidak perlu isi, hanya untuk menjamin fungsi terpanggil di onload
}
