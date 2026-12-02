"""Django models for the Blog Website application."""
from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone


class Category(models.Model):
    """Blog categories e.g. Python, AI, Technology..."""

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, default="📂")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Blog(models.Model):
    """A blog post written by an authenticated user."""

    title = models.CharField(max_length=250)
    slug = models.SlugField(max_length=280, unique=True, blank=True)
    content = models.TextField()
    short_description = models.CharField(max_length=350, blank=True)
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name="blogs"
    )
    image = models.ImageField(upload_to="blog_images/", blank=True, null=True)
    author = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="blogs"
    )
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    views = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            import uuid

            from django.utils.text import slugify

            base = slugify(self.title) or "post"
            self.slug = f"{base}-{uuid.uuid4().hex[:6]}"
        super().save(*args, **kwargs)

    @property
    def like_count(self):
        return self.likes.count()

    @property
    def comment_count(self):
        return self.comments.count()

    def excerpt(self, length=160):
        if self.short_description:
            return self.short_description
        return (self.content[:length] + "...") if len(self.content) > length else self.content


class Comment(models.Model):
    """A comment attached to a blog post."""

    blog = models.ForeignKey(Blog, on_delete=models.CASCADE, related_name="comments")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="comments")
    content = models.TextField(max_length=1000)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.user.username} on {self.blog.title}"


class Like(models.Model):
    """A like placed by a user on a blog post (unique per user+blog)."""

    blog = models.ForeignKey(Blog, on_delete=models.CASCADE, related_name="likes")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="likes")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("blog", "user")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username} likes {self.blog.title}"


class Profile(models.Model):
    """Extended user profile with avatar and bio."""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
    bio = models.TextField(max_length=500, blank=True)
    location = models.CharField(max_length=120, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Profile of {self.user.username}"

    @property
    def blog_count(self):
        return self.user.blogs.count()

    @property
    def total_likes_received(self):
        return sum(blog.like_count for blog in self.user.blogs.all())

    @property
    def total_comments_received(self):
        return sum(blog.comment_count for blog in self.user.blogs.all())
