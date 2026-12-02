"""Seed database with categories, demo users, blogs, likes and comments."""
import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "blogproject.settings")
django.setup()

from django.contrib.auth.models import User

from blog.models import Blog, Category, Comment, Like, Profile
from seed_data import BLOGS, CATEGORIES, COMMENTS


def create_users():
    admin, _ = User.objects.get_or_create(username="admin")
    admin.email = "admin@blogverse.com"
    admin.is_staff = True
    admin.is_superuser = True
    admin.set_password("admin12345")
    admin.save()
    Profile.objects.get_or_create(user=admin)

    specs = [
        ("alice", "alice@blogverse.com", "Python developer and lifelong learner.", "Bangalore, India"),
        ("bob", "bob@blogverse.com", "Web developer sharing my journey.", "London, UK"),
        ("carol", "carol@blogverse.com", "Traveller, writer and AI enthusiast.", "Toronto, Canada"),
    ]
    users = [admin]
    for username, email, bio, loc in specs:
        u, _ = User.objects.get_or_create(username=username)
        u.email = email
        u.set_password(username + "12345")
        u.save()
        p, _ = Profile.objects.get_or_create(user=u)
        p.bio = bio
        p.location = loc
        p.save()
        users.append(u)
    return users


def create_categories():
    for name, slug, desc, icon in CATEGORIES:
        Category.objects.get_or_create(
            name=name, slug=slug, defaults={"description": desc, "icon": icon}
        )


def main():
    users = create_users()
    create_categories()

    for i, (title, cat_slug, desc, content) in enumerate(BLOGS):
        cat = Category.objects.get(slug=cat_slug)
        blog, created = Blog.objects.get_or_create(
            title=title,
            defaults={
                "content": content,
                "short_description": desc,
                "category": cat,
                "author": users[i % len(users)],
                "views": (i + 1) * 37,
            },
        )
        if not created:
            continue
        # Likes
        for u in users[: (i % 3) + 1]:
            Like.objects.get_or_create(blog=blog, user=u)
        # Comments
        for k in range((i % 3) + 1):
            Comment.objects.get_or_create(
                blog=blog,
                user=users[(i + k) % len(users)],
                defaults={"content": COMMENTS[(i + k) % len(COMMENTS)]},
            )

    print("Seed complete!")
    print(f"  Categories: {Category.objects.count()}")
    print(f"  Users: {User.objects.count()}")
    print(f"  Blogs: {Blog.objects.count()}")
    print(f"  Likes: {Like.objects.count()}")
    print(f"  Comments: {Comment.objects.count()}")


if __name__ == "__main__":
    main()