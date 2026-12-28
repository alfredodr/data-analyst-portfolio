"""Builds public/index.html from src/index.template.html, showing the real SQL files on the page.

site.json holds the live address and the repo address. While the live address is empty,
template lines that need it (canonical link, sharing address) are left out.
"""
import html
import json
import pathlib

ROOT = pathlib.Path(__file__).parent
site = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
page = (ROOT / "src/index.template.html").read_text(encoding="utf-8")
if not site["url"]:
    page = "".join(line for line in page.splitlines(keepends=True) if "__SITE__" not in line)
page = page.replace("__SITE__", site["url"].rstrip("/")).replace("__REPO__", site["repo"])
for mark, path in {
    "__LISTS__": "projects/constituent-lists/build_lists.sql",
    "__TOUCH__": "projects/touchpoints/touchpoints.sql",
}.items():
    page = page.replace(mark, html.escape((ROOT / path).read_text(encoding="utf-8")))
(ROOT / "public/index.html").write_text(page, encoding="utf-8", newline="\n")
print("built public/index.html", "" if site["url"] else "(no live address in site.json yet)")
