from pathlib import Path
from html import escape
import json
import re

ROOT = Path("out") if Path("out").is_dir() else Path(".")
BASE = "https://kandie19.github.io"
PERSON_ID = f"{BASE}/#person"
SITE_ID = f"{BASE}/#website"
X_URL = "https://x.com/kandiemasasabi"

PAGES = {
    "index.html": {"title": "Kelvin Kandie | Founder & Chief Executive Officer of AEGIS Guardian Technologies Limited", "description": "Kelvin Kandie — Founder & Chief Executive Officer of AEGIS Guardian Technologies Limited, Systems Architect, AI and Cybersecurity Engineer.", "type": "profile", "schema_type": "ProfilePage", "image": f"{BASE}/profile.jpg.png", "path": "/", "section": "Executive Portfolio"},
    "overview.html": {"title": "Executive Overview | Kelvin Kandie", "description": "Executive overview of Kelvin Kandie, covering systems architecture, artificial intelligence, cybersecurity, distributed systems, cloud architecture and intelligent software engineering.", "type": "website", "schema_type": "ProfilePage", "image": f"{BASE}/profile.jpg.png", "path": "/overview.html", "section": "Executive Overview"},
    "aegis.html": {"title": "A.E.G.I.S. OS | Kelvin Kandie", "description": "A.E.G.I.S. OS — The Autonomous Security Operating System from AEGIS Guardian Technologies Limited, designed for governed security intelligence.", "type": "website", "schema_type": "WebPage", "image": f"{BASE}/assets/branding/aegis-official-lockup.webp", "path": "/aegis.html", "section": "A.E.G.I.S. OS"},
    "architecture.html": {"title": "Systems Architecture | Kelvin Kandie", "description": "Explore Kelvin Kandie's approach to systems architecture, scalable software, distributed systems, cloud platforms, security by design and intelligent automation.", "type": "website", "schema_type": "TechArticle", "image": f"{BASE}/profile.jpg.png", "path": "/architecture.html", "section": "Systems Architecture"},
    "engineering.html": {"title": "Engineering Lab | Kelvin Kandie", "description": "Kelvin Kandie's engineering lab covering AI, cybersecurity, real-time software, data engineering, distributed systems, cloud architecture and intelligent automation.", "type": "website", "schema_type": "CollectionPage", "image": f"{BASE}/profile.jpg.png", "path": "/engineering.html", "section": "Engineering Lab"},
    "repositories.html": {"title": "Projects & Repositories | Kelvin Kandie", "description": "Explore the projects, repositories and engineering work behind Kelvin Kandie's software, systems, analytics, AI and cybersecurity portfolio.", "type": "website", "schema_type": "CollectionPage", "image": f"{BASE}/profile.jpg.png", "path": "/repositories.html", "section": "Projects & Repositories"},
    "dossier.html": {"title": "Executive Dossier | Kelvin Kandie", "description": "Executive dossier for Kelvin Kandie, presenting his systems architecture, AI, cybersecurity, engineering experience, achievements and professional direction.", "type": "profile", "schema_type": "ProfilePage", "image": f"{BASE}/profile.jpg.png", "path": "/dossier.html", "section": "Executive Dossier"},
    "contact.html": {"title": "Contact Kelvin Kandie | Systems Architect", "description": "Contact Kelvin Kandie for conversations about systems architecture, AI, cybersecurity, intelligent platforms, software engineering and technology strategy.", "type": "website", "schema_type": "ContactPage", "image": f"{BASE}/profile.jpg.png", "path": "/contact.html", "section": "Contact"},
}

REDIRECTS = {"about.html": "overview.html", "achievements.html": "dossier.html", "certifications.html": "dossier.html", "experience.html": "dossier.html", "expertise.html": "overview.html"}


def clean_managed_seo(head: str) -> str:
    head = re.sub(r'\s*<!-- PRODUCTION-SEO -->.*?<!-- /PRODUCTION-SEO -->\s*', "\n", head, flags=re.I | re.S)
    managed = [
        r'\s*<link[^>]+rel=["\']canonical["\'][^>]*>',
        r'\s*<meta[^>]+name=["\']description["\'][^>]*>',
        r'\s*<meta[^>]+name=["\']robots["\'][^>]*>',
        r'\s*<meta[^>]+name=["\']author["\'][^>]*>',
        r'\s*<meta[^>]+property=["\']og:[^"\']+["\'][^>]*>',
        r'\s*<meta[^>]+name=["\']twitter:[^"\']+["\'][^>]*>',
    ]
    for pattern in managed:
        head = re.sub(pattern, "", head, flags=re.I | re.S)
    return head


def schema_for(filename: str, meta: dict) -> dict:
    person = {"@type": "Person", "@id": PERSON_ID, "name": "Kelvin Kandie", "url": BASE + "/", "jobTitle": "Founder & Chief Executive Officer", "worksFor": {"@id": "https://aegisguardian.dev/#organization"}, "description": "Kelvin Kandie, Founder & Chief Executive Officer of AEGIS Guardian Technologies Limited and AI systems architect.", "image": f"{BASE}/profile.jpg.png", "sameAs": ["https://github.com/Kandie19", "https://www.linkedin.com/in/kelvin-kandie/", X_URL, "https://www.instagram.com/kandie_masasabi/"], "knowsAbout": ["Systems Architecture", "Artificial Intelligence", "Cybersecurity", "Distributed Systems", "Cloud Architecture", "Data Engineering", "DevOps and Automation", "Software Engineering"]}
    page = {"@type": meta["schema_type"], "@id": f"{BASE}{meta['path']}#page", "url": f"{BASE}{meta['path']}", "name": meta["title"], "description": meta["description"], "isPartOf": {"@id": SITE_ID}, "about": {"@id": PERSON_ID}}
    if meta["schema_type"] == "ProfilePage" or filename == "index.html":
        page["mainEntity"] = {"@id": PERSON_ID}
    graph = [person, {"@type": "Organization", "@id": "https://aegisguardian.dev/#organization", "name": "AEGIS Guardian Technologies Limited", "alternateName": "A.E.G.I.S Guardian Technologies Limited", "url": "https://aegisguardian.dev/", "founder": {"@id": PERSON_ID}}, {"@type": "WebSite", "@id": SITE_ID, "url": BASE + "/", "name": "Kelvin Kandie | Founder & Chief Executive Officer", "description": "Executive technology portfolio of Kelvin Kandie.", "publisher": {"@id": PERSON_ID}}, page]
    if filename == "aegis.html":
        graph.append({"@type": "SoftwareApplication", "@id": f"{BASE}/aegis.html#aegis", "name": "A.E.G.I.S. OS", "applicationCategory": "SecurityApplication", "description": "The Autonomous Security Operating System, designed for governed security intelligence and accountable action.", "publisher": {"@id": "https://aegisguardian.dev/#organization"}, "creator": {"@id": PERSON_ID}, "url": f"{BASE}/aegis.html"})
    return {"@context": "https://schema.org", "@graph": graph}


def seo_block(filename: str, meta: dict, include_schema: bool) -> str:
    schema = json.dumps(schema_for(filename, meta), ensure_ascii=False, separators=(",", ":"))
    schema_tag = f'<script type="application/ld+json">{schema}</script>\n' if include_schema else ""
    return f'''<!-- PRODUCTION-SEO -->
<link rel="canonical" href="{BASE}{meta['path']}">
<meta name="description" content="{escape(meta['description'], quote=True)}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
<meta name="author" content="Kelvin Kandie">
<meta property="og:type" content="{meta['type']}">
<meta property="og:site_name" content="Kelvin Kandie">
<meta property="og:title" content="{escape(meta['title'], quote=True)}">
<meta property="og:description" content="{escape(meta['description'], quote=True)}">
<meta property="og:url" content="{BASE}{meta['path']}">
<meta property="og:image" content="{meta['image']}">
<meta property="og:image:alt" content="Kelvin Kandie — {meta['section']}">
<meta property="og:locale" content="en_KE">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{escape(meta['title'], quote=True)}">
<meta name="twitter:description" content="{escape(meta['description'], quote=True)}">
<meta name="twitter:image" content="{meta['image']}">
<meta name="twitter:image:alt" content="Kelvin Kandie — {meta['section']}">
{schema_tag}<!-- /PRODUCTION-SEO -->
'''


def process_page(filename: str, meta: dict) -> bool:
    path = ROOT / filename
    if not path.exists():
        return False
    html = path.read_text(encoding="utf-8")
    match = re.search(r"<head[^>]*>(.*?)</head>", html, flags=re.I | re.S)
    if not match:
        return False
    original_head = match.group(1)
    head = clean_managed_seo(original_head)
    # A managed JSON-LD block was removed during cleanup. Only preserve
    # independent structured data that actually survives that cleanup.
    had_jsonld = bool(re.search(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>', head, flags=re.I | re.S))
    head = re.sub(r"<title>.*?</title>", lambda _: f"<title>{escape(meta['title'], quote=True)}</title>", head, count=1, flags=re.I | re.S)
    if "<title>" not in head.lower():
        head = f"<title>{escape(meta['title'], quote=True)}</title>" + head
    head = seo_block(filename, meta, include_schema=not had_jsonld) + head
    path.write_text(html[:match.start(1)] + head + html[match.end(1):], encoding="utf-8")
    return True


def process_redirect(filename: str, target: str) -> bool:
    path = ROOT / filename
    if not path.exists():
        return False
    html = path.read_text(encoding="utf-8")
    html = re.sub(r'<meta\s+http-equiv=["\']refresh["\'][^>]*>', f'<meta http-equiv="refresh" content="0;url={target}">', html, flags=re.I)
    if 'name="robots"' not in html.lower():
        html = html.replace("</head>", '<meta name="robots" content="noindex,follow">\n</head>', 1)
    path.write_text(html, encoding="utf-8")
    return True


if __name__ == "__main__":
    processed = sum(process_page(filename, meta) for filename, meta in PAGES.items())
    redirects = sum(process_redirect(filename, target) for filename, target in REDIRECTS.items())
    print(f"SEO injection complete: {processed} canonical pages processed, {redirects} redirect pages checked from {ROOT.resolve()}")
