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
    "operations/index.html",
    "operations/benchmark.html",
    "operations/results.csv",
    "operations/recovery.png",
    "operations/monitor.png",
    "fonts/plex.css",
    "fonts/OFL.txt",
    "fonts/PROVENANCE.txt",
    "fonts/IBMPlexMono-Bold.ttf",
    "fonts/IBMPlexMono-Regular.ttf",
    "fonts/IBMPlexSans-Bold.ttf",
    "fonts/IBMPlexSans-Regular.ttf",
    "fonts/IBMPlexSans-SemiBold.ttf",
    # These nested pages include their own navigation and are copied verbatim.
    "11-incident-triage/labs/index.html",
    "11-incident-triage/kind-lab/index.html",
    "12-gguf-comparator/core.js",
    "local-photo-prep/examples/eingabe.png",
    "local-photo-prep/examples/ausgabe.jpg",
    *(f"{demo}/{name}" for demo in DEMOS if demo != "local-photo-prep"
      for name in ("preview.svg", "preview.de.svg")),
)

# To update a project, review its standalone HTML and pin both commit and file SHA-256.
PROJECTS = {
    "linux-service-reliability-lab": (
        "ea0d05dc17e02008148c7fc06faea50bad195898",
        "e0e4bc7fb68f0e9ea5c1903f79050356e60f7b49bd77d900ea27e7e52231bc49"),
    "infrastructure-maintenance-preflight": (
        "ce3ae0c7aa8f283b502199f38e6cbdaca0967e06",
        "78e966c375e7842b41448fd3c7ff090ff6e2600003805d067c11807dd62d8514"),
    "gpu-capacity-admission-control": (
        "80fe0bb0ce9d839de73fc07991caac8af6b33ca8",
        "7d445cf8de42f25b266a4fbd4ec37244d1df0ec2609382a91a908e587921e079"),
    "benchmark-quality-telemetry": (
        "cbb4f4d509943c9e903cb663abfebe6d57190e95",
        "a0c972b243f03397de4df3f4d85205513a2f0c51f1c4494b367fd620c698ef3c"),
    "read-only-mcp-server": (
        "d8b253ec9d9359c971f34d2d70d44b81373486f6",
        "5777ad22d2b3ce4b25d7b4e4f01b5d30155f4928e924f85f1579e68b4141fcef"),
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
    """Adapt reviewed HTML for Pages while preserving the original default languages."""
    project = repo in PROJECTS
    if repo in ("linux-service-reliability-lab", "infrastructure-maintenance-preflight"):
        # These pinned demos default to German. Only shared ?lang=auto links opt in.
        original = 'let lang=new URLSearchParams(location.search).get("lang")==="en"?"en":"de";'
        if html.count(original) != 1:
            raise ValueError(f"Review demo language selector: {repo}")
        html = html.replace(original, '''const requestedLang = new URLSearchParams(location.search).get("lang");
const useEnglish = requestedLang === "en" ||
  (requestedLang === "auto" && !/^de(?:-|$)/i.test(navigator.language));
let lang = useEnglish ? "en" : "de";''')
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
