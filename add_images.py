"""Generate gradient cover images for blogs and avatars for users, then attach them."""
import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "blogproject.settings")
django.setup()

from PIL import Image, ImageDraw, ImageFont, ImageFilter

from blog.models import Blog
from django.contrib.auth.models import User

BASE = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(BASE, "media", "blog_images")
AVATAR_DIR = os.path.join(BASE, "media", "avatars")
os.makedirs(IMG_DIR, exist_ok=True)
os.makedirs(AVATAR_DIR, exist_ok=True)

# Category colour themes (gradient pairs)
THEMES = {
    "python": ((38, 116, 232), (99, 102, 241)),
    "artificial-intelligence": ((168, 85, 247), (236, 72, 153)),
    "technology": ((14, 165, 233), (59, 130, 246)),
    "web-development": ((16, 185, 129), (45, 212, 191)),
    "education": ((245, 158, 11), (249, 115, 22)),
    "career": ((236, 72, 153), (244, 63, 94)),
    "travel": ((99, 102, 241), (52, 211, 153)),
    "lifestyle": ((217, 70, 239), (251, 146, 60)),
}

FONT_BOLD = r"C:\Windows\Fonts\arialbd.ttf"
FONT_REG = r"C:\Windows\Fonts\arial.ttf"


def hex_step(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def wrap_text(text, font, max_width, draw):
    words = text.split()
    lines, current = [], ""
    for w in words:
        trial = (current + " " + w).strip()
        if draw.textlength(trial, font=font) <= max_width:
            current = trial
        else:
            lines.append(current)
            current = w
    if current:
        lines.append(current)
    return lines


def make_blog_image(path, title, theme):
    W, H = 900, 500
    c1, c2 = theme
    img = Image.new("RGB", (W, H), c1)
    draw = ImageDraw.Draw(img)
    for y in range(H):
        draw.line([(0, y), (W, y)], fill=hex_step(c1, c2, y / H))

    # Decorative circles
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.ellipse([-120, -80, 260, 300], fill=(255, 255, 255, 28))
    od.ellipse([W - 260, H - 220, W + 140, H + 120], fill=(255, 255, 255, 22))
    od.ellipse([W // 2 - 40, -160, W // 2 + 240, 120], fill=(0, 0, 0, 20))
    img = Image.alpha_composite(img.convert("RGBA"), overlay)

    draw = ImageDraw.Draw(img)
    font_title = ImageFont.truetype(FONT_BOLD, 46)
    font_sub = ImageFont.truetype(FONT_REG, 22)

    lines = wrap_text(title, font_title, W - 120, draw)
    y = H // 2 - len(lines) * 30
    for ln in lines:
        tw = draw.textlength(ln, font=font_title)
        draw.text(((W - tw) / 2, y), ln, fill=(255, 255, 255), font=font_title)
        y += 58

    tag = "📝 BlogVerse" if False else "BlogVerse · A Python Django Blog"
    tw = draw.textlength(tag, font=font_sub)
    draw.text(((W - tw) / 2, H - 70), tag, fill=(255, 255, 255, 220), font=font_sub)

    # subtle inner shadow strip at bottom
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    sd.rectangle([0, H - 90, W, H], fill=(0, 0, 0, 70))
    img = Image.alpha_composite(img, shade)
    img.convert("RGB").save(path, "JPEG", quality=92)
    print("  wrote", os.path.basename(path))


def make_avatar(path, initial, c1, c2):
    S = 300
    img = Image.new("RGB", (S, S), c1)
    draw = ImageDraw.Draw(img)
    for y in range(S):
        draw.line([(0, y), (S, y)], fill=hex_step(c1, c2, y / S))
    overlay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.ellipse([S // 2 - 150, -100, S // 2 + 150, 220], fill=(255, 255, 255, 26))
    img = Image.alpha_composite(img.convert("RGBA"), overlay)
    draw = ImageDraw.Draw(img)
    font = ImageFont.truetype(FONT_BOLD, 150)
    tw = draw.textlength(initial, font=font)
    draw.text(((S - tw) / 2, S // 2 - 95), initial, fill=(255, 255, 255), font=font)
    img.convert("RGB").save(path, "JPEG", quality=92)
    print("  wrote", os.path.basename(path))


def main():
    print("Generating blog cover images...")
    blog_files = []
    for blog in Blog.objects.all():
        theme = THEMES.get(blog.category.slug, THEMES["technology"])
        slug_base = blog.slug.split("-")[0] if blog.slug else "post"
        fname = f"blog_{blog.pk}_{slug_base}.jpg"
        path = os.path.join(IMG_DIR, fname)
        make_blog_image(path, blog.title, theme)
        blog.image = os.path.join("blog_images", fname)
        blog.save()
        blog_files.append(fname)
    print(f"  attached images to {len(blog_files)} blogs")

    print("Generating avatars...")
    avatar_themes = {
        "admin": ((99, 102, 241), (168, 85, 247)),
        "alice": ((236, 72, 153), (244, 63, 94)),
        "bob": ((14, 165, 233), (59, 130, 246)),
        "carol": ((16, 185, 129), (45, 212, 191)),
    }
    for u in User.objects.all():
        fname = f"avatar_{u.pk}_{u.username}.jpg"
        path = os.path.join(AVATAR_DIR, fname)
        theme = avatar_themes.get(u.username, ((100, 116, 139), (71, 85, 105)))
        make_avatar(path, u.username[0].upper(), theme[0], theme[1])
        if hasattr(u, "profile"):
            u.profile.avatar = os.path.join("avatars", fname)
            u.profile.save()
    print("DONE - all images attached")


if __name__ == "__main__":
    main()