"""P2-066 source contracts for a local-only unified Business Mission."""
from pathlib import Path
from html.parser import HTMLParser
import json
import re

ROOT=Path(__file__).resolve().parents[1]
SITE=ROOT/"apps/site"
HTML=(SITE/"ecosystem/index.html").read_text("utf-8")
JS=(SITE/"assets/ecosystem.js").read_text("utf-8")
CSS=(SITE/"assets/ecosystem.css").read_text("utf-8")
COMMAND=(SITE/"command/index.html").read_text("utf-8")
SCHEMA=json.loads((ROOT/"contracts/ecosystem/v1/business-mission-export.schema.json").read_text("utf-8"))

class Tags(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids=[]
        self.links=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if "id" in a:self.ids.append(a["id"])
        if tag=="a" and "href" in a:self.links.append(a["href"])

def test_six_stages_and_one_connected_command_surface():
    p=Tags()
    p.feed(HTML)
    assert len(p.ids)==len(set(p.ids))
    for stage in ("discover","build","grow","operate","earn","measure"):
        assert f'id="phase-{stage}"' in HTML
        assert HTML.count(f'data-stage="{stage}"')==2
    assert HTML.count('class="ec-phase"')==6
    assert "aria-label=\"Business mission stages\"" in HTML
    assert 'id="mission-form"' in HTML
    assert 'id="business-idea"' in HTML
    assert 'href="/ecosystem/"' in COMMAND
    for route in ("/command/","/creative/","/workspace/","/engage/",
                  "/intelligence-lab/","/automation/"):
        assert route in p.links
        assert (SITE/route.lstrip("/")).is_dir()
    assert "foundable" not in HTML.lower()

def test_export_integrity_controls_and_no_untrusted_html_injection():
    for token in ('escapeHTML(mission.name)','escapeHTML(mission.idea)',
                  'escapeHTML(mission.audience)','escapeHTML(mission.offer)',
                  '"text/html;charset=utf-8"','"metaautomate-business-website-draft.html"',
                  '"metaautomate-outreach-review.txt"','"metaautomate-business-mission.json"'):
        assert token in JS
    assert "No external action" in HTML or "No cloud storage" in HTML
    assert 'id="outreach-reviewed"' in HTML
    assert 'id="download-outreach" disabled' in HTML
    assert 'id="record-review" class="ec-secondary" disabled' in HTML
    assert 'mission.operationsReviewed' in JS
    assert 'thirdPartyIntegrationUsed:false' in JS
    assert 'productionReady:false' in JS
    for forbidden in ("fetch(","XMLHttpRequest","WebSocket(","localStorage",
                      "sessionStorage","document.write(",".innerHTML","eval("):
        assert forbidden not in JS

def test_brand_responsive_accessibility_and_csp():
    assert 'lang="en"' in HTML
    assert 'href="#main"' in HTML
    assert 'role="status" aria-live="polite"' in HTML
    assert "connect-src 'none'" in HTML
    assert "form-action 'none'" in HTML
    assert 'id="mission-form"' in HTML
    for token in ("--navy:#081c36","--blue:#0788d2","--gold:#e9b84f","--silver:#e2e9f1"):
        assert token in CSS
    for bp in ("1150px","900px","650px","390px"):
        assert "max-width:"+bp in CSS
    assert "100dvh" in CSS
    assert "prefers-reduced-motion:reduce" in CSS
    assert ":focus-visible" in CSS

def test_typed_export_contract_disallows_false_production_claims():
    assert SCHEMA["$schema"].endswith("draft/2020-12/schema")
    assert SCHEMA["additionalProperties"] is False
    assert SCHEMA["properties"]["kind"]["const"]=="META_AUTOMATE_LOCAL_BUSINESS_MISSION"
    assert SCHEMA["properties"]["source"]["const"]=="browser-local"
    assert set(SCHEMA["properties"]["progress"]["properties"]["currentStage"]["enum"])=={
        "discover","build","grow","operate","earn","measure"
    }
    for _,field in SCHEMA["properties"]["assertions"]["properties"].items():
        assert field["const"] is False
    assert set(SCHEMA["properties"]["estimatedUnitEconomics"]["oneOf"][1]["properties"]["currency"]["enum"])=={"NGN","QAR","USD"}

def test_existing_command_and_creative_implementation_untouched():
    for file in ("assets/command-center.js","assets/creative-maker.js",
                 "assets/creative-video.js","assets/unified-workspace.js"):
        assert (SITE/file).is_file(),file
    assert 'class="mission-start"' in COMMAND
    assert COMMAND.count('href="/ecosystem/"')>=3
    assert (SITE/"ecosystem/index.html").is_file()
