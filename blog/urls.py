"""URL routing for the blog application."""
from django.urls import path

from . import views

app_name = "blog"

urlpatterns = [
    path("", views.home, name="home"),
    path("blogs/", views.blog_list, name="blog_list"),
    path("search/", views.search, name="search"),
    path("blog/new/", views.blog_create, name="blog_create"),
    path("blog/<slug:slug>/", views.blog_detail, name="blog_detail"),
    path("blog/<slug:slug>/edit/", views.blog_edit, name="blog_edit"),
    path("blog/<slug:slug>/delete/", views.blog_delete, name="blog_delete"),
    path("blog/<int:pk>/like/", views.toggle_like, name="toggle_like"),
    path("comment/<int:pk>/delete/", views.delete_comment, name="delete_comment"),
    path("category/<slug:slug>/", views.category_blogs, name="category_blogs"),
    # Auth
    path("register/", views.register, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    # User
    path("dashboard/", views.dashboard, name="dashboard"),
    path("my-blogs/", views.my_blogs, name="my_blogs"),
    path("profile/edit/", views.profile_edit, name="profile_edit"),
    path("profile/<str:username>/", views.profile_view, name="profile"),
    path("about/", views.about, name="about"),
]
