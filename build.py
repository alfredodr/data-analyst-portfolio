"""Builds public/index.html from src/index.template.html, showing the real SQL files on the page.

site.json holds the live address, the repo address and the public PostHog project key.
While the address or the key is empty, template lines that need it are left out.
"""
import html
import json
import pathlib

ROOT = pathlib.Path(__file__).parent
site = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
page = (ROOT / "src/index.template.html").read_text(encoding="utf-8")
for field, mark in (("url", "__SITE__"), ("posthog_key", "__POSTHOG__")):
    if not site[field]:
        page = "".join(line for line in page.splitlines(keepends=True) if mark not in line)
page = page.replace("__SITE__", site["url"].rstrip("/")).replace("__REPO__", site["repo"])
page = page.replace("__POSTHOG_HOST__", site["posthog_host"]).replace("__POSTHOG__", site["posthog_key"])
for mark, path in {
    "__LISTS__": "projects/constituent-lists/build_lists.sql",
    "__TOUCH__": "projects/touchpoints/touchpoints.sql",
    "__RETAIN__": "projects/donor-retention/retention.sql",
}.items():
    page = page.replace(mark, html.escape((ROOT / path).read_text(encoding="utf-8")))
(ROOT / "public/index.html").write_text(page, encoding="utf-8", newline="\n")
if site["url"]:
    home = site["url"].rstrip("/")
    (ROOT / "public/robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {home}/sitemap.xml\n", encoding="utf-8", newline="\n")
    (ROOT / "public/sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"  <url><loc>{home}/</loc></url>\n</urlset>\n", encoding="utf-8", newline="\n")
print("built public/index.html;", *(f"no {field} in site.json" for field in ("url", "posthog_key") if not site[field]))
