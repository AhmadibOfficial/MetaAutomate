/* P2-066 Browser-local Business Mission; no AI inference, external actions or persistence. */
(() => {
  "use strict";
  const $=id=>document.getElementById(id);
  const STAGES=["discover","build","grow","operate","earn","measure"];
  const COLORS={
    blue:{accent:"#0788d2",base:"#081c36",light:"#dceeff"},
    gold:{accent:"#e9b84f",base:"#081c36",light:"#fff0cc"},
    teal:{accent:"#0da7a2",base:"#0f2232",light:"#d6fcf7"}
  };
  let mission=null,stage="discover",chosenColor="blue",confirmClear=false;
  const now=()=>new Date().toISOString();
  const trim=(value,max=500)=>typeof value==="string"?
    value.replace(/[\u0000-\u001f\u007f]/g," ").trim().slice(0,max):"";
  const escapeHTML=text=>String(text).replace(/[&<>"']/g,ch=>({
    "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"
  })[ch]);
  function status(value){$("action-status").textContent=value;}
  function show(next){
    if(!STAGES.includes(next))return;
    if(!mission){$("business-idea").focus();status("Describe your idea to begin.");return;}
    stage=next;
    for(const pane of document.querySelectorAll(".ec-phase"))
      pane.hidden=pane.id!=="phase-"+next;
    for(const button of document.querySelectorAll("[data-stage]")){
      if(button.dataset.stage===next)button.setAttribute("aria-current","step");
      else button.removeAttribute("aria-current");
    }
    status("Viewing "+next+". No external actions were executed.");
  }
  for(const b of document.querySelectorAll("[data-stage]"))
    b.addEventListener("click",()=>show(b.dataset.stage));
  for(const b of document.querySelectorAll("[data-next]"))
    b.addEventListener("click",()=>show(b.dataset.next));
  function draftOutreach(){
    const offer=mission.offer==="Offer to define"?"our proposed service or product":mission.offer;
    const audience=mission.audience==="Audience to validate"?
      "people who may benefit from this offer":mission.audience;
    return "Hello,\n\nI'm reaching out on behalf of "+mission.name+
      ". We are exploring "+offer+" for "+audience+
      ". If this is relevant to your work, would you be open to sharing feedback on the problem and what would be useful?\n\n"+
      "Please let me know only if you'd like to continue the conversation.\n\n"+
      "Regards,\n"+mission.name+
      "\n\nDraft only. Verify sender identity, facts, lawful basis, recipient consent and channel terms before outreach.";
  }
  function updatePreview(){
    if(!mission)return;
    $("brief-name").textContent=mission.name;
    $("brief-idea").textContent=mission.idea;
    $("brief-audience").textContent=mission.audience;
    $("brief-offer").textContent=mission.offer;
    $("preview-brand").textContent=mission.name;
    $("preview-offer").textContent=mission.offer;
    $("outreach-draft").textContent=draftOutreach();
    $("brand-preview").style.setProperty("--accent",COLORS[chosenColor].accent);
    for(const b of document.querySelectorAll("[data-color]"))
      b.setAttribute("aria-pressed",String(b.dataset.color===chosenColor));
  }
  function updateMetrics(){
    if(!mission)return;
    $("metric-brief").textContent="1";
    $("metric-site").textContent=String(mission.exports.site);
    $("metric-outreach").textContent=String(mission.exports.outreach);
    $("metric-reviewed").textContent=mission.operationsReviewed?"1":"0";
  }
  $("mission-form").addEventListener("submit",event=>{
    event.preventDefault();
    const idea=trim($("business-idea").value,500);
    if(idea.length<12){
      $("business-idea").setCustomValidity("Describe your idea in at least 12 characters.");
      $("business-idea").reportValidity();
      return;
    }
    $("business-idea").setCustomValidity("");
    mission={
      name:trim($("business-name").value,64)||"Your Business",
      audience:trim($("business-audience").value,100)||"Audience to validate",
      offer:trim($("business-offer").value,110)||"Offer to define",
      idea,createdAt:now(),
      exports:{site:0,outreach:0},operationsReviewed:false,illustration:null
    };
    chosenColor="blue";confirmClear=false;
    $("start-over").textContent="Start a new mission";
    $("outreach-reviewed").checked=false;
    for(const input of document.querySelectorAll("[data-operation]"))input.checked=false;
    $("record-review").disabled=true;
    $("review-status").textContent="Four checks are needed before recording review.";
    $("download-outreach").disabled=true;
    $("currency").value="NGN";
    for(const id of ["unit-price","unit-cost","acq-cost","evidence-note"])$(id).value="";
    $("value-result").textContent="Enter your own amounts to calculate an illustrative contribution per sale.";
    $("mission-subtitle").textContent=mission.name+" · Local preparation · No production actions";
    $("entry").hidden=true;
    $("mission").hidden=false;
    updatePreview();updateMetrics();show("discover");
    status("Business mission prepared locally. Review every output before use.");
  });
  $("business-idea").addEventListener("input",()=>$("business-idea").setCustomValidity(""));
  for(const b of document.querySelectorAll("[data-color]"))
    b.addEventListener("click",()=>{
      if(!mission||!Object.hasOwn(COLORS,b.dataset.color))return;
      chosenColor=b.dataset.color;updatePreview();
    });
  function createWebsite(){
    const p=COLORS[chosenColor],name=escapeHTML(mission.name),
      idea=escapeHTML(mission.idea),audience=escapeHTML(mission.audience),
      offer=escapeHTML(mission.offer);
    // Self-contained HTML; no JS, forms, third-party assets or trackers.
    const style=[
      ":root{color-scheme:dark;font:16px/1.6 system-ui,sans-serif}",
      "*,*::before,*::after{box-sizing:border-box}",
      "body{margin:0;background:"+p.base+";color:#f7fbff}",
      "header{padding:28px max(22px,calc((100% - 1100px)/2));border-bottom:1px solid #ffffff2a}",
      "header strong{font-size:23px;letter-spacing:-.04em}",
      "main{max-width:1100px;margin:auto;padding:clamp(48px,10vw,140px) 24px}",
      "small{color:"+p.light+";letter-spacing:.17em;font-weight:800}",
      "h1{font-size:clamp(35px,7vw,75px);line-height:1.1;letter-spacing:-.055em;max-width:900px;margin:18px 0}",
      "h1 span{color:"+p.accent+"}",
      "p{color:#c1d4e6;max-width:650px;font-size:18px}",
      "section{margin-top:55px;background:#ffffff0b;border:1px solid #ffffff30;border-radius:16px;padding:25px}",
      "h2{font-size:23px}",
      "footer{border-top:1px solid #ffffff2b;padding:26px 24px;color:#9eb5c9;text-align:center}",
      "mark{background:"+p.accent+";color:"+p.base+";padding:2px 7px;border-radius:5px}"
    ].join("\n");
    const headline=offer==="Offer to define"?"A clearer way to bring your idea to life.":offer;
    return [
      "<!doctype html>","<html lang=\"en\">","<head>",
      "<meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">",
      "<meta name=\"color-scheme\" content=\"dark\"><meta name=\"description\" content=\""+offer+"\">",
      "<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'\">",
      "<title>"+name+" | Business Website Draft</title>","<style>",style,"</style></head>",
      "<body>","<header><strong>"+name+"</strong></header>",
      "<main><small>ORIGINAL BUSINESS WEBSITE DRAFT</small>",
      "<h1>"+headline+"</h1>","<p>"+idea+"</p>",
      "<section><small>WHO THIS IS FOR</small><h2>"+audience+"</h2>",
      "<p>Contact details, product claims, prices and customer evidence should be verified and added by the business owner before publishing.</p>",
      "<p><mark>Draft site · Not published</mark></p></section></main>",
      "<footer>"+name+" · Owner review required before publication</footer>",
      "</body></html>"
    ].join("\n");
  }
  function download(text,filename,mime){
    const blob=new Blob([text],{type:mime});
    const url=URL.createObjectURL(blob);
    const a=document.createElement("a");
    a.href=url;a.download=filename;document.body.appendChild(a);a.click();a.remove();
    setTimeout(()=>URL.revokeObjectURL(url),1500);
  }
  $("download-site").addEventListener("click",()=>{
    if(!mission)return;
    download(createWebsite(),"metaautomate-business-website-draft.html","text/html;charset=utf-8");
    mission.exports.site+=1;updateMetrics();
    status("Website downloaded locally. It has not been published.");
  });
  $("outreach-reviewed").addEventListener("change",()=>{
    $("download-outreach").disabled=!$("outreach-reviewed").checked;
    status($("outreach-reviewed").checked?
      "Outreach draft acknowledged for review; no message sent.":
      "Outreach draft held until review acknowledgment.");
  });
  $("download-outreach").addEventListener("click",()=>{
    if(!mission||!$("outreach-reviewed").checked)return;
    download(draftOutreach(),"metaautomate-outreach-review.txt","text/plain;charset=utf-8");
    mission.exports.outreach+=1;updateMetrics();
    status("Outreach draft downloaded. No message was sent.");
  });
  function operationState(){
    const checks=[...document.querySelectorAll("[data-operation]")];
    const complete=checks.every(x=>x.checked);
    if(mission&&mission.operationsReviewed&&!complete){
      mission.operationsReviewed=false;
      $("review-status").textContent="Review reopened because a check was unchecked.";
      updateMetrics();
    }
    $("record-review").disabled=!complete||Boolean(mission&&mission.operationsReviewed);
  }
  for(const input of document.querySelectorAll("[data-operation]"))
    input.addEventListener("change",operationState);
  $("record-review").addEventListener("click",()=>{
    if(!mission||mission.operationsReviewed)return;
    if(![...document.querySelectorAll("[data-operation]")].every(x=>x.checked))return;
    mission.operationsReviewed=true;
    $("record-review").disabled=true;
    $("review-status").textContent="Plan review recorded locally. No execution was authorized.";
    updateMetrics();status("Plan review recorded. No external action occurred.");
  });
  function numericField(id){
    const value=$(id).value.trim();
    if(value==="")return null;
    const n=Number(value);
    return Number.isFinite(n)&&n>=0&&n<=1e9?n:null;
  }
  $("calculate-value").addEventListener("click",()=>{
    if(!mission)return;
    const price=numericField("unit-price"),cost=numericField("unit-cost"),acq=numericField("acq-cost");
    if(price===null||cost===null||acq===null){
      $("value-result").textContent="Enter valid non-negative amounts in all three fields.";
      return;
    }
    const currency=$("currency").value;
    if(!["NGN","QAR","USD"].includes(currency))return;
    const contribution=Math.round((price-cost-acq)*100)/100;
    const fmt=new Intl.NumberFormat("en",{style:"currency",currency,minimumFractionDigits:2,maximumFractionDigits:2});
    $("value-result").textContent="Illustrative contribution per sale: "+fmt.format(contribution)+
      ". Price minus stated direct and acquisition costs only. Taxes, fees, fixed costs, returns and unmeasured expenses are excluded.";
    mission.illustration={currency,plannedPrice:price,estimatedDirectCost:cost,
      estimatedAcquisitionCost:acq,estimatedUnitContribution:contribution,verified:false};
    status("Estimate updated from local assumptions; not actual sales.");
  });
  $("download-report").addEventListener("click",()=>{
    if(!mission)return;
    const report={
      schemaVersion:"1.0.0",kind:"META_AUTOMATE_LOCAL_BUSINESS_MISSION",
      source:"browser-local",createdAt:mission.createdAt,exportedAt:now(),
      business:{name:mission.name,idea:mission.idea,audienceToValidate:mission.audience,
        proposedOffer:mission.offer,brandPalette:chosenColor},
      progress:{websiteDraftExports:mission.exports.site,
        outreachDraftExports:mission.exports.outreach,
        operationalPlanReviewedLocally:mission.operationsReviewed,currentStage:stage},
      estimatedUnitEconomics:mission.illustration,
      userEnteredEvidenceNote:trim($("evidence-note").value,400),
      assertions:{independentlyVerified:false,aiModelInferenceUsed:false,
        customerContacted:false,websitePublished:false,paymentTaken:false,
        thirdPartyIntegrationUsed:false,productionReady:false},
      nextReview:["Verify customers and offer","Verify brand rights and claims",
        "Obtain approvals for external actions","Measure trusted outcomes"]
    };
    download(JSON.stringify(report,null,2)+"\n","metaautomate-business-mission.json","application/json;charset=utf-8");
    status("Business mission JSON downloaded. No claims are independently verified.");
  });
  $("start-over").addEventListener("click",()=>{
    if(!mission)return;
    if(!confirmClear){
      confirmClear=true;$("start-over").textContent="Confirm reset";
      status("Press Confirm reset to clear this browser-tab mission. Files already downloaded are not affected.");
      return;
    }
    mission=null;chosenColor="blue";stage="discover";confirmClear=false;
    $("entry").hidden=false;$("mission").hidden=true;
    $("mission-form").reset();$("start-over").textContent="Start a new mission";
    for(const input of document.querySelectorAll("[data-operation]"))input.checked=false;
    $("outreach-reviewed").checked=false;
    $("review-status").textContent="Four checks are needed before recording review.";
    $("download-outreach").disabled=true;$("record-review").disabled=true;
    status("Local mission cleared. Start with a new non-sensitive idea.");
    $("business-idea").focus();
  });
  status("Ready to prepare a local business mission.");
})();