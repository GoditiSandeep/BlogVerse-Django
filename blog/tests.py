"""Automated tests for the Blog Website application."""
from django.contrib.auth.models import User
from django.db import IntegrityError
from django.test import TestCase
from django.urls import reverse

from .models import Blog, Category, Comment, Like, Profile


class CategoryTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(
            name="Python", slug="python", icon="🐍"
        )

    def test_category_created(self):
        self.assertEqual(self.category.name, "Python")
        self.assertEqual(str(self.category), "Python")

    def test_category_unique_name(self):
        with self.assertRaises(IntegrityError):
            Category.objects.create(name="Python", slug="python-2")


class BlogTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="alice", email="alice@example.com", password="testpass123"
        )
        self.category = Category.objects.create(
            name="Technology", slug="technology", icon="💻"
        )
        self.blog = Blog.objects.create(
            title="My First Blog",
            content="This is the content of my first blog post.",
            short_description="A short description",
            category=self.category,
            author=self.user,
        )

    def test_blog_created(self):
        self.assertEqual(self.blog.title, "My First Blog")
        self.assertEqual(self.blog.like_count, 0)
        self.assertEqual(self.blog.comment_count, 0)
        self.assertIsNotNone(self.blog.slug)

    def test_uniqueness_of_blog_user_like(self):
        Like.objects.create(blog=self.blog, user=self.user)
        with self.assertRaises(IntegrityError):
            Like.objects.create(blog=self.blog, user=self.user)

    def test_like_toggle(self):
        like, created = Like.objects.get_or_create(blog=self.blog, user=self.user)
        self.assertTrue(created)
        self.assertEqual(self.blog.like_count, 1)


class AuthTests(TestCase):
    def test_register_view(self):
        response = self.client.post(
            reverse("blog:register"),
            {
                "username": "bob",
                "email": "bob@example.com",
                "password1": "StrongPass123",
                "password2": "StrongPass123",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username="bob").exists())
        self.assertTrue(Profile.objects.filter(user__username="bob").exists())

    def test_login_view(self):
        User.objects.create_user(
            username="carol", email="carol@example.com", password="testpass123"
        )
        response = self.client.post(
            reverse("blog:login"),
            {"username": "carol", "password": "testpass123"},
        )
        self.assertEqual(response.status_code, 302)

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("blog:dashboard"))
        self.assertNotEqual(response.status_code, 200)


class CommentTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="dave", email="dave@example.com", password="testpass123"
        )
        self.category = Category.objects.create(
            name="Education", slug="education", icon="🎓"
        )
        self.blog = Blog.objects.create(
            title="Lesson", content="Content", category=self.category, author=self.user
        )

    def test_comment_creation(self):
        comment = Comment.objects.create(
            blog=self.blog, user=self.user, content="Great post!"
        )
        self.assertEqual(self.blog.comments.count(), 1)
        self.assertEqual(str(comment), "dave on Lesson")
