/* ==================================== */
/*   BlogVerse — Front-end JavaScript   */
/* ==================================== */

document.addEventListener('DOMContentLoaded', function () {

    /* ---------- Mobile navigation toggle ---------- */
    const navToggle = document.getElementById('navToggle');
    const navMenu = document.getElementById('navMenu');
    if (navToggle && navMenu) {
        navToggle.addEventListener('click', function () {
            navMenu.classList.toggle('open');
            navToggle.classList.toggle('open');
        });
        // Close menu on link click (mobile)
        navMenu.querySelectorAll('a').forEach(function (link) {
            link.addEventListener('click', function () {
                navMenu.classList.remove('open');
            });
        });
    }

    /* ---------- User dropdown toggle ---------- */
    const avatarBtn = document.getElementById('avatarBtn');
    const userDropdown = document.getElementById('userDropdown');
    if (avatarBtn && userDropdown) {
        avatarBtn.addEventListener('click', function (e) {
            e.stopPropagation();
            userDropdown.classList.toggle('show');
        });
        document.addEventListener('click', function (e) {
            if (!userDropdown.contains(e.target)) {
                userDropdown.classList.remove('show');
            }
        });
    }

    /* ---------- Auto-dismiss alerts ---------- */
    document.querySelectorAll('.alert').forEach(function (alert) {
        setTimeout(function () {
            alert.style.transition = 'opacity .5s';
            alert.style.opacity = '0';
            setTimeout(function () { alert.remove(); }, 500);
        }, 5000);
    });

    /* ---------- Alert close buttons ---------- */
    document.querySelectorAll('.alert-close').forEach(function (btn) {
        btn.addEventListener('click', function () {
            btn.closest('.alert').remove();
        });
    });

    /* ---------- Like button (AJAX) ---------- */
    const likeBtn = document.getElementById('likeBtn');
    const likeIcon = document.getElementById('likeIcon');
    const likeLabel = document.getElementById('likeLabel');

    if (likeBtn && typeof LIKE_URL !== 'undefined') {
        likeBtn.addEventListener('click', function () {
            fetch(LIKE_URL, {
                method: 'POST',
                headers: {
                    'X-CSRFToken': getCookie('csrftoken'),
                    'X-Requested-With': 'XMLHttpRequest'
                }
            })
            .then(function (response) {
                if (response.status === 401) {
                    window.location.href = loginUrl || '/login/';
                    throw new Error('Not authenticated');
                }
                return response.json();
            })
            .then(function (data) {
                if (data.liked) {
                    likeBtn.classList.add('liked');
                    likeIcon.textContent = '❤️';
                    likeLabel.textContent = data.like_count + ' Likes';
                } else {
                    likeBtn.classList.remove('liked');
                    likeIcon.textContent = '🤍';
                    likeLabel.textContent = data.like_count + ' Likes';
                }
            })
            .catch(function (err) {
                console.error('Like request failed:', err);
            });
        });
    }

    /* ---------- Sticky navbar shadow on scroll ---------- */
    const navbar = document.getElementById('navbar');
    if (navbar) {
        window.addEventListener('scroll', function () {
            navbar.style.boxShadow = window.scrollY > 10 ? '0 4px 20px rgba(0,0,0,.08)' : 'none';
        });
    }

    /* ---------- CSRF cookie helper ---------- */
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            document.cookie.split(';').forEach(function (cookie) {
                const match = cookie.trim().match(new RegExp('^' + name + '=([^;]*)'));
                if (match) cookieValue = decodeURIComponent(match[1]);
            });
        }
        return cookieValue;
    }

    /* ---------- Form validation helpers ---------- */
    document.querySelectorAll('input[type="password"]').forEach(function (input) {
        input.addEventListener('input', function () {
            if (input.value.length > 0 && input.value.length < 8) {
                input.style.borderColor = '#f59e0b';
            } else if (input.value.length >= 8) {
                input.style.borderColor = '#10b981';
            } else {
                input.style.borderColor = '';
            }
        });
    });

});
