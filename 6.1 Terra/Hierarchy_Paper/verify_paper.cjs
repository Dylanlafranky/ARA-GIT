/* Optional offline checks for both HTML editions. Run node verify_paper.cjs. */
"use strict";
const path=require("node:path");
const fs=require("node:fs");
const {pathToFileURL,fileURLToPath}=require("node:url");
const assert=require("node:assert/strict");
const {openBrowser}=require("./print_paper.cjs");
const edition=name=>pathToFileURL(path.join(__dirname,name)).href;
const reader=edition("ARA_Hierarchy_Reader.html");
const archive=edition("ARA_Hierarchy.html");
const errors=[];
async function start(browser,script=true){
  const page=await browser.newPage({offline:true,javaScriptEnabled:script,viewport:{width:1350,height:900}});
  page.setDefaultTimeout(6000);
  page.on("pageerror",e=>errors.push(e.message));
  page.on("request",r=>{if(!r.url().startsWith("file:"))errors.push("Unexpected request "+r.url())});
  return page;
}
async function audit(page,portable){
  const stats=await page.evaluate(()=>{
    const list=selector=>[...document.querySelectorAll(selector)];
    const ids=list("[id]").map(e=>e.id);
    const anchors=list("a[href]");
    const missing=anchors.filter(e=>e.getAttribute("href").startsWith("#")&&!document.getElementById(e.hash.slice(1)));
    const nav=list("nav a").map(a=>a.hash.slice(1));
    const sections=list("main>section").map(s=>s.id);
    const src=list(".sources li");
    const numbers=src.map(e=>e.value);
    const badCitations=list(".cites a").filter(a=>!a.textContent.startsWith("["+document.getElementById(a.hash.slice(1)).value+"] "));
    return {
      ids:ids.length,unique:new Set(ids).size,
      missing:missing.map(e=>e.href),nav,sections,
      sources:src.length,badNumbers:numbers.filter((n,i)=>n!==i+1),
      badCitations:badCitations.map(a=>a.id),
      links:anchors.filter(a=>a.hash&&a.getAttribute("href").startsWith("#")).length,
      external:anchors.filter(a=>a.protocol==="https:").length,
      files:anchors.filter(a=>a.protocol==="file:"&&!a.getAttribute("href").startsWith("#")).map(a=>a.href),
      local:src.filter(e=>e.firstElementChild.textContent==="Archive").length,
      panels:list("details").length,
      figures:list("figcaption b").map(e=>e.innerText.trim()),
      missingLabels:list("input").filter(e=>!e.labels.length&&!e.hasAttribute("aria-label")).map(e=>e.id),
      hiddenCopy:document.querySelector(".credit").textContent,
      visibleByline:document.querySelector(".byline").textContent,
      text:list("main>section").map(s=>[...s.children].filter(el=>el.tagName!=="DETAILS").map(el=>el.textContent).join(" ")).join(" "),
      isStandalone:list("script[src],link[rel=stylesheet],img[src],iframe,video,audio").length===0,
      paths:/[A-Z]:[\\/]|\.codex[\\/]/.test(document.body.innerText)
    };
  });
  assert.equal(stats.ids,stats.unique);
  for(const key of ["missing","badNumbers","badCitations","missingLabels"])assert.deepEqual(stats[key],[],key);
  assert.deepEqual(stats.nav,stats.sections);
  assert.equal(stats.files.length,portable?0:stats.local);
  assert.equal(stats.local+stats.external,stats.sources);
  assert.deepEqual(stats.figures,Array.from({length:10},(_,i)=>"Figure "+(i+1)));
  for(const filename of stats.files)assert.ok(fs.statSync(fileURLToPath(filename)).isFile(),filename);
  assert.ok(stats.isStandalone && !stats.paths);
  assert.match(stats.visibleByline,/Dylan La Franchi/);
  assert.match(stats.hiddenCopy,/Ai companions/);
  for(const phrase of ["recursive, fractal", "Phase A", "Phase B","Te-ARA","Di-ARA","Scale supplies the movement",
                       "12.74 to 0.77","proposed origin of spacetime"])assert.ok(stats.text.includes(phrase),phrase);
  const {files,text,nav,sections,...other}=stats;
  console.log(portable?"Reading edition":"Archive edition",sections.length,"sections,",other.panels,"panels,",
              stats.links,"internal links,",stats.local,"local and",stats.external,"public records.");
  return stats;
}

async function checkFigures(page){
  const count=await page.evaluate(()=>{
    const get=s=>document.getElementById(s);
    const val=s=>get(s).textContent;
    const ok=(yes,why)=>{if(!yes)throw Error(why)};
    const set=(id,x)=>{const s=get(id);s.value=x;s.dispatchEvent(new Event("input",{bubbles:true}))};
    const eq=(a,b)=>Math.abs(a-b)<.000501;
    get("hideRings").click();
    ok(get("rings").classList.contains("hidden")&&get("hideRings").getAttribute("aria-pressed")==="true","ring off");
    get("hideRings").click();ok(!get("rings").classList.contains("hidden"),"ring on");
    ok(val("readH")==="(0.400, 1.800)","starting contact");
    for(let i=0;i<=360;i++){
      const t=i*Math.PI/180;
      set("waveAngle",i);set("phase",i);set("pushAngle",i);
      ok(eq(+val("waveValue"),1-Math.cos(t)), "wave position "+i);
      ok(eq(+val("readA"),1-Math.cos(t))&&eq(+val("readB"),1+Math.sin(t)), "contact "+i);
      ok(eq(+val("tipAX")+ +val("tipBX"),2)&&val("pairX")==="1.000","momentum "+i);
      if(i===90)ok(val("waveInfo").includes("ridge"),"ridge");
      if(i===180)ok(val("waveInfo").includes("Phase B"),"first pole");
      if(i===270)ok(val("waveInfo").includes("way back"),"return through ridge");
      if(i===360)ok(val("waveInfo").includes("complete"),"full wave");
    }
    for (let i=25;i<=100;i++){
      set("cornerHeight",i);
      const xy=get("cornerSix").transform.baseVal.getItem(0).matrix;
      ok(eq((174-xy.f)*100/144,i)&&val("areaB")===i+"%","triangle "+i);
    }
    document.querySelector('[data-height="50"]').click();ok(val("areaB")==="50%","half height");
    document.querySelector('[data-height="100"]').click();ok(val("areaB")==="100%","regular");
    document.querySelector('[data-pass="1"]').click();ok(val("readH")==="(0.400, 1.800)","first contact");
    document.querySelector('[data-pass="2"]').click();ok(val("readH")==="(0.400, 0.200)","second contact");
    for(let day=0;day<=365;day++){
      set("moonDay",day);
      for(const kind of ["solar","local","offset"]){
        const pt=get(kind+"Track").points.getItem(day),dot=get(kind+"Dot");
        ok(eq(pt.x,dot.cx.baseVal.value)&&eq(pt.y,dot.cy.baseVal.value),"moon tracking "+day);
      }
    }
    ok(val("localTurns")==="13.369 turns"&&val("solarTurns")==="0.999 turns","orbital turns");
    ok(val("moonDate")==="1 Jan 2026","end date");
    ok(new Set([...document.querySelectorAll(".mavenpair")].map(a=>a.dataset.cross)).size===22,"MAVEN crossings");
    return 361*3+76+366;
  });
  await page.locator("#play").click();
  await page.waitForFunction(()=>document.getElementById("play").textContent==="Pause"&&document.getElementById("readA").textContent!=="0.400");
  await page.locator("#play").click();
  assert.equal(await page.locator("#play").textContent(),"Play");
  console.log(count,"slider positions, play/pause, ring history, two contacts and 22 Mars crossings checked.");
}

async function navigation(page,n){
  const $=selector=>page.locator(selector);
  const open=async id=>{
    await page.goto(reader+"#"+id);
    await page.waitForFunction(q=>document.getElementById(q).open,id);
  };
  await open("physics");
  await $("#physics a[href='#tanks']").click();
  await $("#tanks[open] table").waitFor();
  for(const id of ["one-motion","parentage","orbital-plane","light","mars-method","two-planets","scorecard"])
    await open(id);
  await $("#mars-method .cites a[href='#src-maven']").click();
  await $("#bibliography[open] #src-maven").waitFor();
  await $("#sourceSearch").fill("MAVEN 22 crossings");
  assert.equal(await $(".sources li:visible").count(),1);
  assert.ok((await $("#matchCount").innerText()).startsWith("1 of "));
  assert.equal(await $("#src-maven .back").getAttribute("href"),"#cite-maven-2");
  await $("#src-maven .back").click();
  await page.waitForURL(reader+"#cite-maven-2");
  await $("#sourceSearch").fill("no such record anywhere 826219");
  assert.equal(await $(".sources li:visible").count(),0);
  await $("#cite-maven-2").click();
  await $("#src-maven").waitFor();
  assert.equal(await $("#sourceSearch").inputValue(),"");
  await page.evaluate(()=>document.getElementById("expand").click());
  assert.equal(await $("details[open]").count(),n);
  await page.evaluate(()=>document.getElementById("expand").click());
  assert.equal(await $("details[open]").count(),0);
  await open("mapping");
  const printCheck=await page.evaluate(()=>{
    const status=()=>[...document.querySelectorAll("details")].map(d=>d.open);
    const old=status();
    window.dispatchEvent(new Event("beforeprint"));
    const opened=status().every(Boolean);
    window.dispatchEvent(new Event("afterprint"));
    return opened && JSON.stringify(old)===JSON.stringify(status());
  });
  assert.ok(printCheck,"Print must preserve previous evidence state");
  await page.setViewportSize({width:375,height:762});
  await page.goto(reader+"#mars");
  await page.waitForSelector("nav a[aria-current][href='#mars']",{state:"attached"});
  // A second selection can arrive before the first panel's scheduled scroll.
  const rapid=await page.evaluate(async()=>{
    const tick=()=>new Promise(resolve=>requestAnimationFrame(resolve));
    location.hash="spring-share";
    window.dispatchEvent(new HashChangeEvent("hashchange"));
    location.hash="mars";
    await tick();await tick();
    return {current:document.querySelector("nav a[aria-current]")?.hash,
      top:document.getElementById("mars").getBoundingClientRect().top};
  });
  assert.ok(rapid.current==="#mars" && rapid.top>=0 && rapid.top<=132,
    "Rapid navigation landed at "+JSON.stringify(rapid));
  const before=await page.evaluate(()=>scrollY);
  const rect=await $(".jump").boundingBox();
  const select=()=>page.mouse.click(rect.x+8,rect.y+7);
  await select();
  await $("#contents.show").waitFor();
  await page.keyboard.press("Escape");
  assert.ok(Math.abs(before-await page.evaluate(()=>scrollY))<2,"Menu must retain reading position");
  await select();
  await $("nav a[href='#scale']").click();
  await page.waitForURL(reader+"#scale");
  assert.equal(await $(".jump").getAttribute("aria-expanded"),"false");
  console.log("Panel links, repeated citation, search, expand/close, print restore and mobile menu checked.");
}
async function widths(page){
  await page.evaluate(()=>document.querySelectorAll("details").forEach(e=>e.open=true));
  for(const width of [320,360,390,480,501,670,768,931,1024,1340]){
    await page.setViewportSize({width,height:835});
    const broken=await page.evaluate(()=>{
      const issues=[];
      const w=document.documentElement.clientWidth;
      if(document.documentElement.scrollWidth>w+1)issues.push("document");
      for(const el of document.querySelectorAll("figure,.toolbar,.toolbar>*,table,td,summary,pre,.sources li,nav a,svg[role=img]")){
        const box=el.getBoundingClientRect();
        if(!box.width)continue;
        if(box.left< -1||box.right>w+1||el.scrollWidth>el.clientWidth+3)
          issues.push([el.tagName,el.className?.toString(),el.textContent.trim().slice(0,28)]);
      }
      return issues;
    });
    assert.deepEqual(broken,[],"Overflow at "+width+"px "+JSON.stringify(broken.slice(0,4)));
  }
  console.log("All panels open at 10 viewport widths, 320 to 1340 pixels.");
}

(async()=>{
  const browser=await openBrowser();
  try{
    const page=await start(browser);
    await page.goto(archive);
    const local=await audit(page,false);
    await page.goto(reader);
    const portable=await audit(page,true);
    assert.equal(local.text,portable.text);
    assert.equal(local.sources,portable.sources);
    await checkFigures(page);
    await navigation(page,portable.panels);
    await widths(page);
    const plain=await start(browser,false);
    await plain.goto(reader);
    await plain.setViewportSize({width:375,height:800});
    await plain.locator("#tanks summary").click();
    assert.ok(await plain.locator("#tanks table").isVisible());
    assert.ok(await plain.locator("#contents nav").isVisible());
    assert.equal(await plain.locator("button:visible").count(),0);
    assert.deepEqual(errors,[]);
    console.log("Script-free reading and offline request checks passed.");
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});

