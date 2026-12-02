# 📝 BlogVerse — Python Django Blog Website

A complete, modern, colourful and fully-functional blog website built with **Python & Django**.
Includes authentication, blog CRUD, likes, comments, search, categories, user dashboards, profiles and a fully-configured admin panel.

## ✨ Features

- 🏠 **Attractive Homepage** — Hero section, featured / latest / popular blogs, categories, search, CTA
- 🔐 **User Authentication** — Register, login (username/email), logout (Django secure auth)
- ✍️ **Blog Management** — Logged-in users can create, edit and delete their own blogs only
- 📖 **Blog Details** — Large image, author, date, category, full content, likes, comments, related blogs
- ❤️ **Like System** — AJAX toggle, one like per user per blog (unique constraint), live count
- 💬 **Comment System** — Users can comment and delete their own comments (authorization enforced)
- 🔍 **Search** — By blog title, content, author or category, with "no results" message
- 📂 **Categories** — Python, AI, Technology, Web Development, Education, Career, Travel, Lifestyle
- 📊 **User Dashboard** — Total blogs / likes / comments / views, my blogs, recent blogs, activity
- 👤 **User Profiles** — Username, email, avatar, bio, blog count, user's blogs, join date; editable
- 🛡️ **Security** — CSRF protection, password hashing, login required, ownership checks, form validation
- 🎨 **Design** — Colourful gradients, shadow cards, hover animations, responsive & mobile-friendly

## 🛠️ Technology

- **Python 3.14** + **Django 5.2**
- HTML5, CSS3, JavaScript (vanilla, AJAX for likes)
- SQLite database
- Pillow for image uploads

## 📁 Project Structure

```
blog Website/
├── manage.py
├── requirements.txt
├── seed.py / seed_data.py        # Optional: seed demo content
├── blogproject/                  # Django project
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py / asgi.py
├── blog/                         # Django app
│   ├── models.py                 # Category, Blog, Comment, Like, Profile
│   ├── views.py
│   ├── forms.py
│   ├── urls.py
│   ├── admin.py
│   ├── tests.py
│   ├── context_processors.py
│   └── templatetags/custom_tags.py
├── templates/                    # HTML templates (base.html + pages)
├── static/                       # CSS, JS, favicon
└── media/                        # Uploaded images
```

## 🚀 Running the Project

```bash
# 1. Create & activate a virtual environment (recommended)
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # macOS / Linux

# 2. Install dependencies
pip install -r requirements.txt

# 3. Prepare the database
python manage.py makemigrations
python manage.py migrate

# 4. (Optional) Seed demo content — 8 categories, 4 users, 8 blogs, likes & comments
python seed.py

# 5. Create an admin superuser (or use seeded admin account from seed.py)
python manage.py createsuperuser

# 6. Run the server
python manage.py runserver
```

Open **http://127.0.0.1:8000/** in your browser.

### Demo accounts (from `seed.py`)

| Role    | Username | Password   |
|---------|----------|------------|
| Admin   | admin    | admin12345 |
| Writer  | alice    | alice12345 |
| Writer  | bob      | bob12345   |
| Writer  | carol    | carol12345 |

Admin panel: **http://127.0.0.1:8000/admin/**

## 🧪 Testing

```bash
python manage.py check      # system checks
python manage.py test blog  # 9 automated tests (models, auth, comments)
```

## 🔗 Main URLs

| URL                     | Description            |
|-------------------------|------------------------|
| `/`                     | Home page              |
| `/blogs/`               | All blogs (filter/sort)|
| `/search/?q=python`     | Search                 |
| `/blog/<slug>/`         | Blog detail            |
| `/blog/new/`            | Write a blog (login)   |
| `/dashboard/`           | User dashboard (login) |
| `/profile/<username>/`  | Public profile         |
| `/register/` · `/login/`| Auth pages             |
| `/admin/`               | Django admin           |

## 🔐 Security Notes

- Owner-only edit/delete with server-side checks (`blog.author != request.user`)
- Comment deletion restricted to the comment author
- `login_required` on create/edit/delete/dashboard/profile-edit
- CSRF on every form; unique constraint on `Like(blog, user)`
- Django password hashing and built-in validators

---

Built with 💜 using Python & Django.