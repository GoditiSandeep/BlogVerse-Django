"""Custom template tags and filters for the Blog application."""
from django import template
from django.utils import timezone

register = template.Library()


@register.filter
def timesince_short(value):
    """Human-friendly relative time like '5m ago', '3h ago', '2d ago'."""
    if not value:
        return ""
    delta = timezone.now() - value
    seconds = int(delta.total_seconds())
    if seconds < 60:
        return "just now"
    minutes = seconds // 60
    if minutes < 60:
        return f"{minutes}m ago"
    hours = minutes // 60
    if hours < 24:
        return f"{hours}h ago"
    days = hours // 24
    if days < 30:
        return f"{days}d ago"
    months = days // 30
    if months < 12:
        return f"{months}mo ago"
    years = months // 12
    return f"{years}y ago"


@register.filter
def placeholder(value, default="📄"):
    """Fallback text when a field (e.g. image) is empty."""
    return value if value else default
