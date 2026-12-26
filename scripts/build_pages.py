"""Build a static GitHub Pages artifact from reviewed public inputs only."""
import argparse
import hashlib
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GITHUB = "https://github.com/matesc4"
SHOWCASE = f"{GITHUB}/github-showcase/blob/main/"
DEMOS = (
    "01-late-responses", "02-save-while-typing", "03-copy-feedback",
    "04-mesh-edges", "05-gguf-metadata", "06-jsonl-check", "07-zip-contents",
    "08-accent-search", "09-write-conflicts", "10-folder-inventory",
    "11-incident-triage", "12-gguf-comparator", "13-evidence-recovery",
    "document-review-demo", "local-photo-prep", "tool-use-case-study",
)
ASSETS = (
    "Messung.html",
    "fonts/plex.css",
    "fonts/OFL.txt",
    "fonts/PROVENANCE.txt",
    "fonts/IBMPlexMono-Bold.ttf",
    "fonts/IBMPlexMono-Regular.ttf",
    "fonts/IBMPlexSans-Bold.ttf",
    "fonts/IBMPlexSans-Regular.ttf",
    "fonts/IBMPlexSans-SemiBold.ttf",
    # This nested page includes its own navigation and must be copied verbatim.
    "11-incident-triage/labs/index.html",
    "12-gguf-comparator/core.js",
    "local-photo-prep/examples/eingabe.png",
    "local-photo-prep/examples/ausgabe.jpg",
    *(f"{demo}/{name}" for demo in DEMOS if demo != "local-photo-prep"
      for name in ("preview.svg", "preview.de.svg")),
)

# To update a project, review its standalone HTML and pin both commit and file SHA-256.
PROJECTS = {
    "linux-service-reliability-lab": (
        "0cd67e787b2cfe459a45115ddd21df775c017f8e",
        "677c235feef9163200cf531eeca339e11e10f0d95c1e1c297199e42d2bab4e57"),
    "infrastructure-maintenance-preflight": (
        "e54d35c143df9ece76234f91d556e277dfd04121",
        "11d620441f866e39814a58a2f46bdc52f0bad0883c4585dd177b71249107dbc3"),
    "gpu-capacity-admission-control": (
        "265a3070804e117ddd3df03ab51ca2fc91c08e77",
        "581e3817e937f3d3f106ae4744a26c6d62dec15c719c49e298623daf82eded6b"),
    "benchmark-quality-telemetry": (
        "fccd9f78c59f64d10fb447b4151613e767a3b48f",
        "e7746ec0f388f1246e2fe0d02b0fbaf701a24a2ecddea98bf66524d93c4b86eb"),
    "read-only-mcp-server": (
        "c02e608db05393efe8265acac8a62df75ff32854",
        "348712e3cce99f6a2f9dd9540369f770471b68cc481f5e68bc1ec7825bd6186d"),
}


def fetch_project(repo):
    commit, digest = PROJECTS[repo]
    url = f"https://raw.githubusercontent.com/matesc4/{repo}/{commit}/index.html"
    with urllib.request.urlopen(url, timeout=30) as response:
        content = response.read(256 * 1024)
        if response.geturl() != url or hashlib.sha256(content).hexdigest() != digest:
            raise ValueError(f"Unexpected project file: {repo}")
    return content.decode("utf-8")


def read_public(root, name):
    path = root / name
    if path.resolve(strict=True) != path or not path.is_file():
        raise ValueError(f"Expected regular file without symlinks: {name}")
    return path.read_bytes()


def web_demo(html, repo):
    """Keep the original language logic. Only rewrite exact document literals."""
    project = repo in PROJECTS
    base = (f"{GITHUB}/{repo}/blob/{PROJECTS[repo][0]}/" if project
            else f"{SHOWCASE}{repo}/")
    docs = r"README(?:\.en|\.de)?\.md|examples\.json|beispiele\.json"
    html = re.sub(rf"""(["'])({docs})\1""",
                  lambda m: f"{m[1]}{base}{m[2]}{m[1]}", html)
    if "../index.html" in html:
        return html

    # Some pages have no explicit body tag. Insert before their first main/header.
    back = "../../index.html" if project else "../index.html"
    en, de = (("README.md", "README.de.md") if project else ("README.en.md", "README.md"))
    links = f"""
<div id="portfolio-links">
  <div lang="en"><a href="{back}?lang=en">← All samples</a><a href="{base}{en}">GitHub ↗</a></div>
  <div lang="de"><a href="{back}?lang=de">← Alle Arbeitsproben</a><a href="{base}{de}">GitHub ↗</a></div>
</div>
"""
    style = """
#portfolio-links>div{display:flex;justify-content:space-between;align-items:center;
  flex-wrap:wrap;max-width:1100px;width:93%;margin:auto}
#portfolio-links a{color:#08665c;font:650 15px/1.5 system-ui,sans-serif;padding:11px 0}
html:lang(de) #portfolio-links [lang=en],html:lang(en) #portfolio-links [lang=de]{display:none}
"""
    html = html.replace("</style>", style + "</style>", 1)
    html, count = re.subn(r"(?=<(?:main|header)\b)", links, html, count=1)
    if not count or "document.documentElement.lang" not in html:
        raise ValueError(f"Review demo navigation: {repo}")
    return html


def build(root, output):
    root = root.resolve(strict=True)
    if output.exists() or output.is_symlink():
        raise FileExistsError(f"Choose a fresh output directory: {output}")
    gallery = read_public(root, "index.html").decode("utf-8")
    gallery = gallery.replace("const hosted = location.hostname === 'matesc4.github.io';",
                              "const hosted = true;")
    if "const hosted = true;" not in gallery:
        raise ValueError("Gallery is missing the Pages navigation switch")
    gallery = re.sub(r'href="((?:[\w-]+/)?README(?:\.en|\.de)?\.md)"',
                     rf'href="{SHOWCASE}\1"', gallery)
    pages = {"index.html": gallery.encode("utf-8")}
    for demo in DEMOS:
        name = f"{demo}/index.html"
        pages[name] = web_demo(read_public(root, name).decode("utf-8"), demo).encode("utf-8")
    for name in ASSETS:
        pages[name] = read_public(root, name)
    for repo in PROJECTS:
        pages[f"projects/{repo}/index.html"] = web_demo(fetch_project(repo), repo).encode("utf-8")

    output.mkdir(parents=True)
    for name, content in pages.items():
        path = output / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    print(f"Built {len(pages)} files in {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("_site"))
    build(ROOT, parser.parse_args().output)
