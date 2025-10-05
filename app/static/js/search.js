function initSearch() {
    const searchInput = document.getElementById("searchInput");
    const postContainer = document.getElementById("postContainer");
    const spinner = document.getElementById("spinner");

    let offset = 5;
    let allLoaded = false;
    let isSearching = false;

    if (searchInput) {
        searchInput.addEventListener("input", debounce(function () {
            const q = searchInput.value.trim();
            isSearching = !!q;
            spinner.classList.remove("hidden");

            fetch(`/search?q=${encodeURIComponent(q)}`)
                .then(response => response.text())
                .then(html => {
                    postContainer.innerHTML = html;
                    spinner.classList.add("hidden");
                    if (!isSearching) {
                        offset = 5;
                        allLoaded = false;
                    }
                })
                .catch(() => spinner.classList.add("hidden"));
        }, 300));
    }
}

function initLazyLoad() {
    const postContainer = document.getElementById("postContainer");
    let offset = 5;
    let isLoading = false;
    let allLoaded = false;

    window.addEventListener('scroll', () => {
        if (isLoading || allLoaded) return;

        if ((window.innerHeight + window.scrollY) >= document.body.offsetHeight - 200) {
            isLoading = true;
            fetch(`/load_more_posts?offset=${offset}&limit=5`)
                .then(res => res.text())
                .then(html => {
                    const temp = document.createElement("div");
                    temp.innerHTML = html;
                    const posts = temp.querySelectorAll('.post-card');
                    if (posts.length === 0) {
                        allLoaded = true;
                        return;
                    }
                    posts.forEach(post => postContainer.appendChild(post));
                    offset += posts.length;
                    isLoading = false;
                })
                .catch(err => {
                    console.error("Load error:", err);
                    isLoading = false;
                });
        }
    });
}
