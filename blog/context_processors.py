"""Context processors to inject shared data into all templates."""
from .models import Category


def global_context(request):
    """Provide navigation categories to every template."""
    categories = Category.objects.all()[:8]
    return {"nav_categories": categories}
