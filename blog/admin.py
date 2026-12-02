"""Django Admin configuration for the Blog Website."""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User

from .models import Blog, Category, Comment, Like, Profile


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "icon", "blog_count", "created_at")
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}
    list_filter = ("created_at",)

    @admin.display(description="Blogs")
    def blog_count(self, obj):
        return obj.blogs.count()


@admin.register(Blog)
class BlogAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "author",
        "category",
        "views",
        "like_count",
        "comment_count",
        "created_at",
        "updated_at",
    )
    list_filter = ("category", "created_at", "author")
    search_fields = ("title", "content", "short_description", "author__username")
    prepopulated_fields = {"slug": ("title",)}
    date_hierarchy = "created_at"
    readonly_fields = ("views", "created_at", "updated_at")

    @admin.display(description="Likes")
    def like_count(self, obj):
        return obj.like_count

    @admin.display(description="Comments")
    def comment_count(self, obj):
        return obj.comment_count


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("content_preview", "blog", "user", "created_at")
    search_fields = ("content", "user__username", "blog__title")
    list_filter = ("created_at",)
    date_hierarchy = "created_at"

    @admin.display(description="Comment")
    def content_preview(self, obj):
        return obj.content[:60] + ("..." if len(obj.content) > 60 else "")


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ("blog", "user", "created_at")
    search_fields = ("user__username", "blog__title")
    list_filter = ("created_at",)


class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False


class UserAdminWithProfile(BaseUserAdmin):
    inlines = (ProfileInline,)


admin.site.unregister(User)
admin.site.register(User, UserAdminWithProfile)
