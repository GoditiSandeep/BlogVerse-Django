"""Views for the Blog Website application."""
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import (
    BlogForm,
    CommentForm,
    ProfileForm,
    UserLoginForm,
    UserRegisterForm,
    UserUpdateForm,
)
from .models import Blog, Category, Comment, Like, Profile

DEFAULT_CATEGORIES = [
    ("Python", "python", "🐍"),
    ("Artificial Intelligence", "artificial-intelligence", "🤖"),
    ("Technology", "technology", "💻"),
    ("Web Development", "web-development", "🌐"),
    ("Education", "education", "🎓"),
    ("Career", "career", "🚀"),
    ("Travel", "travel", "✈️"),
    ("Lifestyle", "lifestyle", "✨"),
]


def _ensure_default_categories():
    """Create the default category list if it does not exist yet."""
    for name, slug, icon in DEFAULT_CATEGORIES:
        Category.objects.get_or_create(
            name=name, slug=slug, defaults={"icon": icon}
        )


def home(request):
    """Landing page with hero, featured, latest, popular blogs and categories."""
    _ensure_default_categories()

    featured = (
        Blog.objects.filter(category__isnull=False)
        .annotate(like_total=Count("likes"))
        .order_by("-like_total", "-created_at")[:4]
    )

    latest = Blog.objects.select_related("author", "category")[:6]
    popular = (
        Blog.objects.annotate(like_total=Count("likes"))
        .order_by("-like_total", "-created_at")[:3]
    )
    categories = Category.objects.annotate(blog_total=Count("blogs"))

    context = {
        "featured": featured,
        "latest_blogs": latest,
        "popular_blogs": popular,
        "categories": categories,
        "total_blogs": Blog.objects.count(),
        "total_users": User.objects.count(),
    }
    return render(request, "blog/home.html", context)


def blog_list(request):
    """List all blogs with optional search and category filtering."""
    _ensure_default_categories()

    query = request.GET.get("q", "").strip()
    category_slug = request.GET.get("category", "").strip()
    sort = request.GET.get("sort", "latest")

    blogs = Blog.objects.select_related("author", "category").all()

    if query:
        blogs = blogs.filter(
            Q(title__icontains=query)
            | Q(content__icontains=query)
            | Q(short_description__icontains=query)
            | Q(author__username__icontains=query)
            | Q(author__first_name__icontains=query)
            | Q(author__last_name__icontains=query)
            | Q(category__name__icontains=query)
        )

    current_category = None
    if category_slug:
        current_category = get_object_or_404(Category, slug=category_slug)
        blogs = blogs.filter(category=current_category)

    if sort == "popular":
        blogs = blogs.annotate(like_total=Count("likes")).order_by(
            "-like_total", "-created_at"
        )
    elif sort == "oldest":
        blogs = blogs.order_by("created_at")
    else:
        blogs = blogs.order_by("-created_at")

    blogs = blogs[:18]
    categories = Category.objects.annotate(blog_total=Count("blogs"))

    context = {
        "blogs": blogs,
        "categories": categories,
        "query": query,
        "current_category": current_category,
        "sort": sort,
        "has_results": len(blogs) > 0,
    }
    return render(request, "blog/blog_list.html", context)


def blog_detail(request, slug):
    """Full blog detail page with likes, comments and related blogs."""
    blog = get_object_or_404(
        Blog.objects.select_related("author", "category"), slug=slug
    )
    Blog.objects.filter(pk=blog.pk).update(views=blog.views + 1)
    blog.views += 1

    comments = blog.comments.select_related("user").all()
    related = (
        Blog.objects.filter(category=blog.category)
        .exclude(pk=blog.pk)
        .select_related("author", "category")[:3]
    )

    liked_by_user = False
    if request.user.is_authenticated:
        liked_by_user = blog.likes.filter(user=request.user).exists()

    if request.method == "POST":
        if not request.user.is_authenticated:
            messages.warning(request, "Please login to comment.")
            return redirect("blog:login")
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.blog = blog
            comment.user = request.user
            comment.save()
            messages.success(request, "Your comment has been posted.")
            return redirect("blog:blog_detail", slug=blog.slug)
    else:
        form = CommentForm()

    context = {
        "blog": blog,
        "comments": comments,
        "related_blogs": related,
        "form": form,
        "liked_by_user": liked_by_user,
    }
    return render(request, "blog/blog_detail.html", context)


def category_blogs(request, slug):
    """All blogs belonging to one category."""
    category = get_object_or_404(Category, slug=slug)
    blogs = (
        Blog.objects.filter(category=category)
        .select_related("author", "category")
        .order_by("-created_at")
    )
    context = {"category": category, "blogs": blogs}
    return render(request, "blog/category_blogs.html", context)


@login_required
def blog_create(request):
    """Create a new blog post."""
    if request.method == "POST":
        form = BlogForm(request.POST, request.FILES)
        if form.is_valid():
            blog = form.save(commit=False)
            blog.author = request.user
            blog.save()
            messages.success(request, "Your blog has been published! 🎉")
            return redirect("blog:blog_detail", slug=blog.slug)
    else:
        form = BlogForm()
    return render(
        request, "blog/blog_form.html", {"form": form, "title": "Write a Blog"}
    )


@login_required
def blog_edit(request, slug):
    """Edit an existing blog (author only)."""
    blog = get_object_or_404(Blog, slug=slug)
    if blog.author != request.user:
        messages.error(request, "You can only edit your own blogs.")
        return redirect("blog:blog_detail", slug=blog.slug)

    if request.method == "POST":
        form = BlogForm(request.POST, request.FILES, instance=blog)
        if form.is_valid():
            form.save()
            messages.success(request, "Your blog has been updated. ✏️")
            return redirect("blog:blog_detail", slug=blog.slug)
    else:
        form = BlogForm(instance=blog)
    return render(
        request,
        "blog/blog_form.html",
        {"form": form, "title": "Edit Blog", "blog": blog},
    )


@login_required
def blog_delete(request, slug):
    """Delete a blog (author only)."""
    blog = get_object_or_404(Blog, slug=slug)
    if blog.author != request.user:
        messages.error(request, "You can only delete your own blogs.")
        return redirect("blog:blog_detail", slug=blog.slug)

    if request.method == "POST":
        blog.delete()
        messages.success(request, "Your blog has been deleted. 🗑️")
        return redirect("blog:dashboard")
    return render(request, "blog/blog_delete.html", {"blog": blog})


@require_POST
def toggle_like(request, pk):
    """Toggle a like on a blog post. Returns JSON."""
    if not request.user.is_authenticated:
        return JsonResponse({"error": "login_required"}, status=401)

    blog = get_object_or_404(Blog, pk=pk)
    like, created = Like.objects.get_or_create(blog=blog, user=request.user)
    if not created:
        like.delete()

    return JsonResponse(
        {
            "liked": created,
            "like_count": blog.like_count,
        }
    )


@require_POST
def delete_comment(request, pk):
    """Delete a comment owned by the current user."""
    if not request.user.is_authenticated:
        return redirect("blog:login")
    comment = get_object_or_404(Comment, pk=pk)
    if comment.user != request.user:
        messages.error(request, "You can only delete your own comments.")
        return redirect("blog:blog_detail", slug=comment.blog.slug)
    blog_slug = comment.blog.slug
    comment.delete()
    messages.success(request, "Comment deleted.")
    return redirect("blog:blog_detail", slug=blog_slug)


def search(request):
    """Search blogs by title, content, author or category."""
    query = request.GET.get("q", "").strip()
    results = Blog.objects.none()
    if query:
        results = (
            Blog.objects.select_related("author", "category")
            .filter(
                Q(title__icontains=query)
                | Q(content__icontains=query)
                | Q(short_description__icontains=query)
                | Q(author__username__icontains=query)
                | Q(author__first_name__icontains=query)
                | Q(category__name__icontains=query)
            )
            .order_by("-created_at")
        )
    return render(
        request,
        "blog/search.html",
        {"query": query, "results": results, "count": results.count()},
    )



def register(request):
    """Create a new user account."""
    if request.user.is_authenticated:
        return redirect("blog:home")
    if request.method == "POST":
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            Profile.objects.get_or_create(user=user)
            login(request, user)
            messages.success(request, f"Welcome, {user.username}! 🎉")
            return redirect("blog:home")
    else:
        form = UserRegisterForm()
    return render(request, "auth/register.html", {"form": form})


def login_view(request):
    """Log the user in via username/email + password."""
    if request.user.is_authenticated:
        return redirect("blog:home")
    if request.method == "POST":
        form = UserLoginForm(data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            messages.success(
                request, f"Welcome back, {form.get_user().username}! 👋"
            )
            return redirect("blog:dashboard")
    else:
        form = UserLoginForm()
    return render(request, "auth/login.html", {"form": form})


def logout_view(request):
    """Log the user out."""
    if request.user.is_authenticated:
        logout(request)
        messages.success(request, "You have been logged out. Goodbye!")
    return redirect("blog:home")


@login_required
def dashboard(request):
    """User dashboard with stats and recent activity."""
    user = request.user
    my_blogs = user.blogs.select_related("category").all()
    total_likes = sum(blog.like_count for blog in my_blogs)
    total_comments = sum(blog.comment_count for blog in my_blogs)
    total_views = sum(blog.views for blog in my_blogs)
    recent_blogs = (
        Blog.objects.select_related("author", "category")
        .exclude(author=user)[:3]
    )
    recent_comments = Comment.objects.filter(user=user).select_related("blog")[:5]

    context = {
        "profile": user.profile,
        "total_blogs": my_blogs.count(),
        "total_likes": total_likes,
        "total_comments": total_comments,
        "total_views": total_views,
        "my_blogs": my_blogs[:6],
        "recent_blogs": recent_blogs,
        "recent_comments": recent_comments,
    }
    return render(request, "blog/dashboard.html", context)


@login_required
def my_blogs(request):
    """List of all blogs created by the current user."""
    blogs = request.user.blogs.select_related("category").all()
    return render(request, "blog/my_blogs.html", {"blogs": blogs})


def profile_view(request, username):
    """Public profile page showing a user's information and blogs."""
    user = get_object_or_404(
        User.objects.select_related("profile"), username=username
    )
    blogs = user.blogs.select_related("category").all()
    context = {
        "profile_user": user,
        "blogs": blogs,
        "total_likes": sum(blog.like_count for blog in blogs),
        "total_comments": sum(blog.comment_count for blog in blogs),
    }
    return render(request, "blog/profile.html", context)


@login_required
def profile_edit(request):
    """Update the current user's account + profile."""
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileForm(request.POST, request.FILES, instance=profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, "Your profile has been updated. ✨")
            return redirect("blog:profile", username=request.user.username)
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileForm(instance=profile)
    return render(
        request,
        "blog/profile_edit.html",
        {"user_form": user_form, "profile_form": profile_form},
    )


def about(request):
    """Static about page."""
    return render(request, "blog/about.html")


def custom_404(request, exception):
    return render(request, "404.html", status=404)

