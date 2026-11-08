#!/usr/bin/env python3
"""Real Chromium verification for P2-066 business mission, six viewports and exports.

Local HTTP only. No production infrastructure, accounts, external customers,
provider requests, payment systems or AI. Uses synthetic, XSS-like input.
"""
from __future__ import annotations
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import json
from playwright.sync_api import sync_playwright,expect

ROOT=Path(__file__).resolve().parents[1]
SITE=ROOT/"apps/site"
OUT=ROOT/"artifacts/ecosystem"
OUT.mkdir(parents=True,exist_ok=True)

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*_args):pass

def check_overflow(page,width):
    dimensions=page.evaluate("""() => ({
      viewport:document.documentElement.clientWidth,
      document:document.documentElement.scrollWidth
    })""")
    assert dimensions["document"]<=dimensions["viewport"]+2,(width,dimensions)

def open_page(browser,base,width,height,errors,external):
    context=browser.new_context(
        viewport={"width":width,"height":height},
        is_mobile=width<=650,has_touch=width<=650,
        reduced_motion="reduce",accept_downloads=True,
    )
    page=context.new_page()
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.route("**/*",lambda route:route.continue_()
       if route.request.url.startswith(base+"/")
       else (external.append(route.request.url),route.abort()))
    response=page.goto(base+"/ecosystem/",wait_until="load")
    assert response and response.status==200
    expect(page).to_have_title("Business Mission — MetaAutomate")
    expect(page.locator("#mission-form")).to_be_visible()
    expect(page.locator("#mission")).to_be_hidden()
    check_overflow(page,width)
    return context,page

def prepare(page,unsafe_name=False):
    page.locator("#business-idea").fill(
        "A service connecting local agricultural businesses with verified suppliers."
    )
    page.locator("#business-name").fill("Farm Trust <img src=x onerror=alert(1)>" if unsafe_name else "Farm Trust")
    page.locator("#business-audience").fill("Independent merchants")
    page.locator("#business-offer").fill("Verified supply introductions")
    page.locator("#create-mission").click()
    expect(page.locator("#mission")).to_be_visible()
    expect(page.locator("#entry")).to_be_hidden()
    expect(page.locator("#brief-idea")).to_contain_text("local agricultural businesses")
    expect(page.locator("#phase-discover")).to_be_visible()
    expect(page.locator("#phase-build")).to_be_hidden()

def verify_downloads_and_gates(page):
    page.locator('.ec-progress [data-stage="build"]').click()
    expect(page.locator("#phase-build")).to_be_visible()
    page.locator('[data-color="gold"]').click()
    expect(page.locator('[data-color="gold"]')).to_have_attribute("aria-pressed","true")
    with page.expect_download() as item:
        page.locator("#download-site").click()
    file=Path(item.value.path()).read_text(encoding="utf-8")
    assert "<!doctype html>" in file
    assert "Verified supply introductions" in file
    assert "Farm Trust" in file
    assert "<img src=x" not in file
    assert "<script" not in file.lower()
    assert "default-src 'none'" in file
    expect(page.locator("#metric-site")).to_have_text("1")

    page.locator('.ec-progress [data-stage="grow"]').click()
    expect(page.locator("#download-outreach")).to_be_disabled()
    expect(page.locator("#outreach-draft")).to_contain_text("Independent merchants")
    page.locator("#outreach-reviewed").check()
    expect(page.locator("#download-outreach")).to_be_enabled()
    with page.expect_download() as item:
        page.locator("#download-outreach").click()
    draft=Path(item.value.path()).read_text(encoding="utf-8")
    assert "Draft only." in draft
    assert "Verify sender identity" in draft
    expect(page.locator("#metric-outreach")).to_have_text("1")

    page.locator('.ec-progress [data-stage="operate"]').click()
    expect(page.locator("#record-review")).to_be_disabled()
    for i in range(4):
        page.locator("[data-operation]").nth(i).check()
    expect(page.locator("#record-review")).to_be_enabled()
    page.locator("#record-review").click()
    expect(page.locator("#review-status")).to_contain_text("No execution was authorized")
    expect(page.locator("#record-review")).to_be_disabled()
    expect(page.locator("#metric-reviewed")).to_have_text("1")
    page.locator("[data-operation]").last.uncheck()
    expect(page.locator("#metric-reviewed")).to_have_text("0")
    page.locator("[data-operation]").last.check()
    page.locator("#record-review").click()
    expect(page.locator("#metric-reviewed")).to_have_text("1")

    page.locator('.ec-progress [data-stage="earn"]').click()
    page.locator("#currency").select_option("NGN")
    page.locator("#unit-price").fill("120")
    page.locator("#unit-cost").fill("50")
    page.locator("#acq-cost").fill("10")
    page.locator("#calculate-value").click()
    expect(page.locator("#value-result")).to_contain_text("60.00")
    expect(page.locator("#value-result")).to_contain_text("Illustrative")
    page.locator('.ec-progress [data-stage="measure"]').click()
    page.locator("#evidence-note").fill("Needs buyer research and permission")
    with page.expect_download() as result:
        page.locator("#download-report").click()
    report=json.loads(Path(result.value.path()).read_text("utf-8"))
    assert report["business"]["audienceToValidate"]=="Independent merchants"
    assert report["progress"]["websiteDraftExports"]==1
    assert report["progress"]["outreachDraftExports"]==1
    assert report["progress"]["operationalPlanReviewedLocally"] is True
    assert report["estimatedUnitEconomics"]["estimatedUnitContribution"]==60
    assert report["assertions"] and all(v is False for v in report["assertions"].values())
    assert report["userEnteredEvidenceNote"]=="Needs buyer research and permission"

    page.locator("#start-over").click()
    expect(page.locator("#start-over")).to_have_text("Confirm reset")
    expect(page.locator("#mission")).to_be_visible()
    page.locator("#start-over").click()
    expect(page.locator("#entry")).to_be_visible()
    expect(page.locator("#mission")).to_be_hidden()
    # Security-negative exercise is separate from founder-facing screenshots.
    prepare(page,unsafe_name=True)
    page.locator('.ec-progress [data-stage="build"]').click()
    with page.expect_download() as second:
        page.locator("#download-site").click()
    escaped=Path(second.value.path()).read_text("utf-8")
    assert "Farm Trust &lt;img src=x onerror=alert(1)&gt;" in escaped
    assert "Farm Trust <img" not in escaped
    assert "<script" not in escaped.lower()

def main():
    handler=partial(Quiet,directory=str(SITE))
    server=ThreadingHTTPServer(("127.0.0.1",0),handler)
    thread=Thread(target=server.serve_forever,daemon=True)
    thread.start()
    base="http://127.0.0.1:"+str(server.server_address[1])
    errors,external,results=[],[],[]
    sizes=[(1440,900),(1024,768),(768,1024),(390,844),(360,780),(320,690)]
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True)
            try:
                for width,height in sizes:
                    context,page=open_page(browser,base,width,height,errors,external)
                    page.screenshot(path=str(OUT/f"ecosystem-entry-{width}px.png"),full_page=True)
                    prepare(page)
                    check_overflow(page,width)
                    if width==1440:
                        page.screenshot(path=str(OUT/"ecosystem-desktop.png"),full_page=True)
                        page.locator('.ec-progress [data-stage="build"]').click()
                        page.screenshot(path=str(OUT/"ecosystem-build-desktop.png"),full_page=True)
                        page.locator('.ec-progress [data-stage="discover"]').click()
                        verify_downloads_and_gates(page)
                    else:
                        page.locator('.ec-progress [data-stage="build"]').click()
                        expect(page.locator("#phase-build")).to_be_visible()
                        page.locator('.ec-progress [data-stage="measure"]').click()
                        expect(page.locator("#phase-measure")).to_be_visible()
                        page.screenshot(path=str(OUT/f"ecosystem-{width}px.png"),full_page=True)
                    check_overflow(page,width)
                    results.append({"width":width,"height":height,"pass":True})
                    context.close()
                context=browser.new_context()
                page=context.new_page()
                for route in ("/command/","/creative/","/workspace/","/engage/",
                              "/intelligence-lab/","/automation/"):
                    response=page.goto(base+route,wait_until="domcontentloaded")
                    assert response and response.status==200,route
                context.close()
            finally:
                browser.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
    assert not errors,errors
    assert not external,external
    record={
        "type":"LOCAL_CHROMIUM_ACCEPTANCE","views":results,
        "website_exported_locally":True,
        "outreach_only_after_review":True,
        "operational_execution":False,"payments":False,
        "network_requests_outside_loopback":external,
        "errors":errors,
        "real_screen_reader_accepted":False,
        "production_deployment_verified":False,
        "customer_records_used":False
    }
    (OUT/"acceptance.json").write_text(json.dumps(record,indent=2)+"\n","utf-8")
    print("PASS: six responsive viewports, XSS-safe local website, review gates, math, export and reset")

if __name__=="__main__":
    main()
