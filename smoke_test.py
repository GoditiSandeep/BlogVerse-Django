"""Smoke test: verify every page renders with HTTP 200."""
import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "blogproject.settings")
django.setup()

from django.test import Client

anon = Client()
lines = []


def check(label, r, expected=200):
    ok = r.status_code == expected
    lines.append(f"  {'OK' if ok else 'FAIL':8} ({r.status_code}) {label}")
    if not ok:
        lines.append("       " + r.content[:300].decode(errors="replace").replace("\n", " "))


PAGES = [
    "/", "/blogs/", "/search/", "/search/?q=python", "/about/", "/login/", "/register/",
    "/category/python/", "/category/technology/", "/category/travel/",
    "/blogs/?category=python", "/blogs/?sort=popular",
]

lines.append("=== Anonymous pages ===")
for url in PAGES:
    check(url, anon.get(url))

from blog.models import Blog

blogs = list(Blog.objects.all()[:3])
lines.append("=== Blog detail pages ===")
for b in blogs:
    check(f"/blog/{b.slug}/", anon.get(f"/blog/{b.slug}/"))

lines.append("=== Login flow ===")
r = anon.post("/login/", {"username": "alice", "password": "alice12345"})
check("POST /login/ (should redirect)", r, 302)
check("GET /dashboard/", anon.get("/dashboard/"))
check("GET /my-blogs/", anon.get("/my-blogs/"))
check("GET /profile/alice/", anon.get("/profile/alice/"))
check("GET /profile/edit/", anon.get("/profile/edit/"))
check("GET /blog/new/", anon.get("/blog/new/"))

lines.append("=== Security checks (anonymous) ===")
r = Client().get("/dashboard/")
check("anonymous GET /dashboard/ (should redirect)", r, 302)
r = Client().get("/blog/new/")
check("anonymous GET /blog/new/ (should redirect)", r, 302)

lines.append("=== Like toggle ===")
blog = blogs[0]
r = anon.post(f"/blog/{blog.pk}/like/", HTTP_X_REQUESTED_WITH="XMLHttpRequest")
lines.append(f"  like: {r.status_code} {r.json() if r.status_code == 200 else 'ERROR'}")
r2 = anon.post(f"/blog/{blog.pk}/like/", HTTP_X_REQUESTED_WITH="XMLHttpRequest")
lines.append(f"  unlike: {r2.status_code} {r2.json() if r2.status_code == 200 else 'ERROR'}")

report = "\n".join(lines)
with open("_smoke_report.txt", "w", encoding="utf-8") as f:
    f.write("SMOKE TEST REPORT\n==================\n" + report + "\n")
print("report written")