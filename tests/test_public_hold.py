"""Temporary site delivery: eight existing social destinations, no business UI."""
from html.parser import HTMLParser
from pathlib import Path
import re
import xml.etree.ElementTree as ET
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "apps/site"
HOLD = ROOT / "apps/public-hold"

class Notice(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = set()
        self.assets = set()
        self.scripts = 0
        self.forms = 0
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "a":
            self.links.add(a["href"])
        if tag == "img":
            self.assets.add(a["src"])
        if tag == "script":
            self.scripts += 1
        if tag == "form":
            self.forms += 1
        if tag == "link":
            self.assets.add(a["href"])

def test_every_original_route_is_covered():
    source = {p.relative_to(SOURCE) for p in SOURCE.rglob("index.html")}
    hold = {p.relative_to(HOLD) for p in HOLD.rglob("index.html")}
    assert source == hold
    assert (HOLD/"404.html").read_bytes() == (HOLD/"index.html").read_bytes()
    for path in source:
        assert (HOLD/path).read_bytes() == (HOLD/"index.html").read_bytes()

def test_only_existing_social_links_and_local_assets():
    old = (SOURCE/"company/index.html").read_text()
    known = set(re.findall(r'href="(https://(?:youtube\.com|www\.linkedin\.com|instagram\.com|twitter\.com|facebook\.com|tiktok\.com|whatsapp\.com|t\.me)[^"]+)"', old))
    assert len(known) == 8
    text = (HOLD/"index.html").read_text()
    p = Notice()
    p.feed(text)
    assert p.links == known | set(["mailto:metaautomating@gmail.com?subject=MetaAutomate%20waitlist&body=Hello%20MetaAutomate%2C%0D%0A%0D%0APlease%20add%20me%20to%20the%20waitlist%20and%20email%20me%20when%20MetaAutomate%20launches.%0D%0A%0D%0AThank%20you.","mailto:metaautomating@gmail.com?subject=MetaAutomate%20business%20enquiry"])
    assert not p.scripts and not p.forms
    assert "<h1>Under development</h1>" in text
    assert "script-src 'none'" in text and "connect-src 'none'" in text
    assert len(p.assets) == 10
    for asset in p.assets:
        assert asset.startswith("/assets/") and (HOLD/asset.lstrip("/")).is_file()

def test_no_old_browser_application_or_demo_data_in_publish_directory():
    assert not list(HOLD.rglob("*.js"))
    assert not list(HOLD.rglob("*.json"))
    assert (HOLD/"assets/metaautomate-mark.webp").read_bytes() == (SOURCE/"assets/metaautomate-mark.webp").read_bytes()
    icons = list(HOLD.glob("assets/*.svg"))
    assert len(icons) == 8
    for svg in icons:
        tree = ET.parse(svg)
        assert tree.getroot().tag.endswith("svg")
        assert not any(x.tag.endswith("script") for x in tree.iter())
