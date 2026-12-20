/* Rebuild the A4 reading edition from the portable HTML in an offline browser.
   Requires Node.js and Playwright with Edge or Chromium. No downloads. */
"use strict";
const path = require("node:path");
const fs = require("node:fs");
const {pathToFileURL} = require("node:url");
const {chromium} = require(require.resolve("playwright", {paths:[__dirname,
  path.join(process.env.USERPROFILE || "",".cache","codex-runtimes","codex-primary-runtime","dependencies","node")]}));
const input=path.join(__dirname,"ARA_Hierarchy_Reader.html");
const defaultFile=path.join(__dirname,"output","pdf","ARA_Framework.pdf");

async function openBrowser(){
  const options={headless:true, args:["--disable-background-networking","--no-first-run"]};
  if(process.env.ARA_BROWSER) return chromium.launch({...options,executablePath:process.env.ARA_BROWSER});
  if (process.platform==="win32"){
    try {return await chromium.launch({...options,channel:"msedge"})}
    catch { /* Try the installed Playwright browser below. */ }
  }
  return chromium.launch(options);
}

function prepareBook(){
  const $=id=>document.getElementById(id);
  const assert=(ok,msg)=>{if(!ok)throw Error(msg)};
  const pages=[];
  const copy=node=>node.cloneNode(true).outerHTML;
  // Skip the interactive controls and choose just the named evidence for the printed text.
  function part(id,start=0,end){
    const root=$(id);
    assert(root,"Missing section "+id);
    const el=root.matches("details")?root.querySelector(".evidence"):root;
    const children=Array.from(el.children).filter(e=>!e.matches("details,.cites,.guide,.endline"));
    if(end===undefined)end=children.length;
    assert(start<end&&end<=children.length,"Contents changed in "+id);
    return children.slice(start,end).map(copy).join("");
  }
  const title=(label,h,id)=>'<p class="kicker">'+label+'</p><h2'+(id?' id="'+id+'"':'')+'>'+h+'</h2>';
  const h=s=>"<h3>"+s+"</h3>";
  const box=(label,words)=>'<div class="box"><h4>'+label+'</h4>'+words+'</div>';
  const page=(id,description,record,keys,html,style="")=>{
    const citations=keys.split(" ").map(key=>{
      const ref=$("src-"+key);
      assert(ref,"Missing record "+key);
      return ref.value;
    });
    const links=citations.sort((a,b)=>a-b).map(i=>'<span>'+i+'</span>').join(" · ");
    pages.push({id,description,html,style,record,links});
  };
  const short=(key,text)=>{
    const row=$("src-"+key);
    const link=row.querySelector('a[href^="https:"]');
    return '<li><b>'+row.value+'</b><a href="'+link.href+'">'+text+'</a></li>';
  };

  page("abstract","Overview","Axiomatic H2 · Tree rings · Flow comparison · MAVEN","universal rings composition maven",
    copy($("start"))+part("abstract")+'<div class="index"></div>',"front");
  page("reading","A first reading","Tree rings · Midpoint and inversion","rings reverse geometry",
    part("reading")+'<p class="footnote">The measured midpoint can move differently from the tree’s centre of mass.</p>');
  page("reasoning","The geometric premise","The ideal boundary · The two halves of a cycle","aprilcurve circle sphere parentarc",
    part("reasoning",0,9));
  page("flip","The flip","Spring simulations T478 and T480 · Orientation Q50 and Q51","settling portpower leadchange twocount headings reversal",
    title("The geometric premise","What causes the flip?")+part("reasoning",10,12)+
    part("two-and-four",0,1)+h("Three ways to read a spring")+part("spring-flip",1,5)+
    box("When the group turns, which paths turn with it?",part("flip-tests",4,6)));
  page("hierarchy","How the hierarchy fits together","The two meanings of child · The proposed hierarchy","cutlevels roles parent order new",
    part("hierarchy",0,4)+part("hierarchy",5,8)+part("hierarchy",9));
  page("information","Information and Polarity","Measuring a share · Te-ARA and the whole","positive te teaxiom gradient",
    part("information",0,4)+part("polarity")+
    box("What changes with the boundary?",'<p>Two participants supply 0.25 and 1.25 of the whole 2. The rest supply 0.50. The larger partner contributes 62.5% of the whole, yet 83.3% of the pair. The pair reading is 1.667.</p>'));
  page("connection","Connection","Information³ · Water transfer · Hydraulic rig T499","axiom exchange transfer rig traversal",
    part("connection",0,5)+h("Count what crosses the boundary")+part("tanks",0,3)+part("connection",5)+part("hierarchy",4,5));
  page("scale","Scale","Di-ARA · Nested spans · The eight-turn spring T482","di projection springstudy springhalf",
    part("scale")+box("The same spring, two releases",'<p>In simulation T482 two central turns split their energy almost identically at half storage. Their combined share of the whole differed, 31.19% versus 20.37%. The original forecast of a higher storage reading at the later handover missed. This comparison came afterwards.</p>'));
  page("time","Time","Alternating phases · Visits and time order","cogs phase memory maths",
    part("time")+box("A check on the return",'<p>Under this switching rule, a return requires a whole number of laps and an even number of steps. The first joint return takes 6, 4, 10 and 6 steps on the four circuits above.</p>'));
  page("space","Space","Sixth-point construction · Equal-radius areas","order maths geometry",
    part("space")+box("A remaining ambiguity",'<p>Even a complete circle can be a slice of many spheres. Move the centre a distance d perpendicular to a circle of radius R. A sphere of radius √(R² + d²) through the same circle still fits. A measurement outside the plane could distinguish them.</p>'));
  page("rolling","The rolling contact","Tusi couple · The contact reconstruction","tusi roll rollcode geometry",
    part("rolling"));
  page("mechanics","Physics tests","July comparison · Three flow models · Loss under noise","composition flowcounts flowsample hidden noisereport",
    part("mechanics",0,3)+h("Can the pair recover the outer balance?")+part("physics",1,5)+
    h("How much was lost, and where?")+part("mechanics",3,4)+part("physics",7,8));
  page("newton","Opposition and motion","Newton’s laws · Axiomatic Theorem 2.5 · Oscillator","newtonlaws opposites diameters oscillator",
    title("Mechanics","How Newton’s laws enter the sphere argument")+part("mechanics",5,8)+
    part("opposite",1,3)+box("Where is the circle in a spring?",part("physics",9)));
  page("sweep","What a curve can lose","Landau–Zener calculation · Two-electron partitions T498","sweepref sweeppath atom atomrows",
    title("Two checks from quantum mechanics","Same curve, two transfer probabilities")+
    '<p>An entire Landau–Zener curve can lose a common scale.</p>'+part("sweep",0,5)+
    '<p>Measuring the minimum gap 2g distinguishes the two cases. Combine it with the slope v/(2g) at the centre and the missing scale is restored.</p>'+
    h("Why the semicircle reappears in hydrogen")+part("hydrogen",0,4));
  page("handover","Climate signals","Ocean and atmosphere T338 · Ant movement T486","ocean windows antrows antdata",
    part("handover",0,6)+h("What the two numbers retain")+part("ocean-example",0,2)+part("ocean-example",3)+
    box("A crossing is a separate question from a forecast",'<p>In the ant study T486, one side of the comparison measured a returning forager’s fullness and the other the colony’s. The rule predicted a move deeper into the nest above 1 and towards the entrance below 1. It got 339 of 639 moves right. The comparison was retrospective and used the colony’s eventual saturation level. The ridge alone gave little guidance.</p>'));
  page("breath","Breathing and prediction","Recorded respiratory signals · T491 and T491B","fantasia breathplan breathcalc breathaudit",
    title("Recorded signals","Can a halfway crossing help predict a turn?")+part("handover",7)+
    h("What was known in advance?")+
    '<p>On a first interval in the PhysioNet Fantasia records, the symmetric rule lost to repeating the last matching duration. The team then used a different group of 20 people to learn separate remaining times for rises and falls. It tested that revision on later minutes of the first group’s recordings. At the crossing, the rule allowed 45.85% of the previous rising duration on a rise or 64.91% of the previous falling duration on a fall.</p>'+
    '<p>A hit required at least 250 ms of warning and an error of at most 250 ms. The revision hit 3,347 of 5,844 turns. The percentages above weight each person equally. The three-duration comparison came later. The revised rule beat it for 11 of 20 people. A fresh test would fix both methods before scoring new participants.</p>');
  page("carried-motion","Sun, Earth and Moon","Projected positions · JPL Horizons · January 1996 turn","horizons earthtrack moontrack tidalspeed",
    part("carried-motion",0,7)+
    '<p>From Earth, track the distances to the Sun and the Moon. At a turn of their ratio, both change at the same fractional rate.</p>'+part("carried-motion",8));
  page("tidal-ratio","Interpreting a near match","Tidal ratio · The two-end reading · Partial periods","turns coreaddress spinnumbers wallfit arcnote",
    title("The solar system","What does a near match mean?")+part("tidal-ratio",0,4)+
    h("Does Earth advance 2° per spin?")+part("spin")+
    box("What did the shorter arcs recover?",'<p>Timing short orbital arcs near 0.25 and 0.50 and adding distances at their ends gave a useful reconstruction. On 25 matched returns, changing the tracked centre from Earth to the Earth–Moon centre of mass reduced the mean absolute error from 23.16 to 1.90 minutes. Another choice of arcs did better still at 0.44 minute. The full returns were already known.</p>'));
  page("gravity","The proposed origin of gravity","Connection and Scale · Two ideal spherical interiors","movement pull gone interiors neighbourmath",
    part("gravity",0,5)+'<p>One trial used distance S and a candidate for Connection, C = g/S. Doubling S and halving C gives the same pull g. Measuring the pull alone cannot choose between them.</p>'+h("How could the same pull hide two interiors?")+part("neighbours")+part("gravity",5));
  page("light","Light and time","T459 · Three lensed quasars · Q22B · A separate flip test","lenspub lensrule delays lightpaths flipresults",
    title("The proposed parent","Can light tell us about Time?")+part("light")+
    h("What if we predict the flip directly?")+part("flip-tests",1,3)+
    box("What would strengthen the argument?",'<p>Either proposal would gain support from a second observation that the proposed mechanism predicts before anyone measures it. The records above test different consequences. Agreement on one would still leave the other open.</p>'));
  page("mars","A worked case on Mars","G1 · MAVEN transfer · Velocity and shape checks","gplan gstates greference maven gchecks",
    part("mars")+box("What did the calculation leave out?",'<p>Each estimate used five velocities from the JPL orbit. Positions from that same reconstruction supplied the distances kept for scoring.</p>'));
  page("limits","Findings and limits","Evidence by level · Reading the Axiomatic through the tests","catalog reviewtests bridge",
    part("limits")+part("scorecard"));
  page("next","Proposed tests","Measurement plan · Recovery criterion · Rolling protocol · Rig","practice criterion roll rigplan",
    title("Research programme","How to put the framework to work")+
    part("method")+h("Three tests that could change the claim")+part("next"));
  page("records","Sources and reproducibility","Full evidence register in the interactive reading edition","geometry records checks marsreplay",
    part("records")+h("Reading the evidence")+
    '<p>Numbers in the footer identify entries in the source register of <b>ARA_Hierarchy_Reader.html</b>, working paper 0.3. That edition contains the complete argument, interactive figures, calculations and additional evidence. The full set of original records requires the ARA repository.</p>'+
    '<ol class="sources-short">'+[
      ["antdata","Baltiansky et al. · Forager movement, eLife"],
      ["uci","Helwig et al. · Hydraulic system monitoring, UCI"],
      ["tusi","Weisstein · Hypocycloid, MathWorld"],
      ["newtonlaws","NASA Glenn · Newton’s laws of motion"],
      ["sweepref","Tokmakoff · Landau–Zener transition probability"],
      ["fantasia","Peng and Lipsitz · Fantasia Database, PhysioNet"],
      ["horizons","JPL · Horizons system manual"],
      ["lenspub","Tewes et al. · Quasar time delays in RX J1131−1231"],
      ["gfield","poliastro · The J₂ perturbation of a gravity field"]
    ].map(([key,label])=>short(key,label)).join("")+'</ol>'+
    h("Rechecking the paper")+
    '<p>Use the unpacked reader package and Python 3.10 or later. The first Mars run leaves the reference distances unopened. The second scores the same estimates. Without Python, inspect the 22 rows in <b>checks/crossings.csv</b>.</p>'+
    '<pre>python -B checks/verify_geometry.py\npython -B checks/mars_replay.py\npython -B checks/mars_replay.py --score</pre>'+
    '<p class="footnote">See <b>sources.csv</b> for paths, line numbers and SHA-256 fingerprints.</p>');

  const pad=n=>String(n).padStart(2,"0");
  const toc=[
    ["reading","Reading the tree rings"],["handover","Climate and breathing"],
    ["reasoning","Sphere, wave and flip"],["carried-motion","Sun, Earth and Moon"],
    ["hierarchy","The proposed hierarchy"],["gravity","Gravity and light"],
    ["information","The six roles"],["mars","The Mars case"],
    ["rolling","The rolling contact"],["limits","Findings and limits"],
    ["mechanics","Physics and quantum tests"],["next","Tests and sources"]
  ];
  const book=document.createElement("div");
  book.className="book";
  for(const [i,p] of pages.entries()){
    const sheet=document.createElement("article");
    sheet.className="sheet "+p.style;sheet.id="p-"+p.id;
    sheet.innerHTML=(i?'<div class="running"><a href="#p-abstract">ARA &nbsp; / &nbsp; The framework</a><span>'+p.description+'</span></div>':"")+
        '<div class="bodycopy">'+p.html+'</div><div class="pagebottom"><div><b>'+p.record+'</b><span>Register &nbsp; '+p.links+'</span></div>'+
        '<a href="#p-abstract">'+pad(i+1)+' &nbsp;/&nbsp; '+pages.length+'</a></div>';
    book.append(sheet);
  }
  const first=book.querySelector(".index");
  first.innerHTML='<h3>In this paper</h3><nav aria-label="Contents">'+toc.map(([key,title])=>{
    const n=pages.findIndex(p=>p.id===key)+1;
    assert(n>0,"Absent page "+key);
    return '<a href="#p-'+key+'"><b>'+pad(n)+'</b>'+title+'</a>';
  }).join("")+'</nav><p>Open the accompanying HTML edition for the interactive figures and the full evidence behind each section.</p>';
  book.querySelectorAll(".interact,button,input,.passnote,.rollread .buttons,.moonday label,.explain .angle").forEach(e=>e.remove());
  book.querySelectorAll('a[href^="#"]').forEach(link=>{
    const id=link.hash.slice(1);
    if (id.startsWith("p-"))return;
    const sheet=pages.find(p=>p.id===id);
    const target=sheet||book.querySelector('[id="'+id+'"]');
    if(!target)link.removeAttribute("href");
    else if(sheet)link.setAttribute("href","#p-"+id);
  });
  const links=[...book.querySelectorAll('a[href^="#"]')].map(a=>a.hash);
  for(const hash of links)assert(book.querySelector(hash),"Dangling link "+hash);
  const ids=[...book.querySelectorAll("[id]")].map(e=>e.id);
  assert(ids.length===new Set(ids).size,"Repeated ID in print selections");
  return {html:book.outerHTML,style:document.querySelector("style").textContent,
          title:document.title,pages:pages.length};
}

async function printBook(dest){
  const browser=await openBrowser();
  try{
    const page=await browser.newPage({offline:true,viewport:{width:1220,height:960}});
    const failures=[];
    page.on("pageerror",e=>failures.push(e.message));
    page.on("request",r=>{if(!r.url().startsWith("file:"))failures.push("Unexpected request "+r.url())});
    await page.goto(pathToFileURL(input).href);
    await page.locator('[data-pass="1"]').click();
    const book=await page.evaluate(prepareBook);
    const css=fs.readFileSync(path.join(__dirname,"reader_print.css"),"utf8");
    // Use a script-free document so opening the print dialog cannot reset any figure.
    await page.goto("about:blank");
    await page.emulateMedia({media:"print"});
    await page.setContent('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>'+book.title+'</title><style>'+
      book.style+"\n"+css+"</style></head><body>"+book.html+"</body></html>");
    const gaps=await page.evaluate(async()=>{
      await document.fonts.ready;
      return [...document.querySelectorAll(".sheet")].map(s=>{
        const foot=s.querySelector(".pagebottom").getBoundingClientRect();
        const content=s.querySelector(".bodycopy").getBoundingClientRect();
        const overflow=[...s.querySelectorAll('.bodycopy>*,table,svg,pre')].filter(e=>e.getBoundingClientRect().right>content.right+2);
        return [s.id.slice(2),Math.floor(foot.top-content.bottom),overflow.map(e=>e.tagName)];
      });
    });
    console.log("Clearance above running foot in pixels\n"+gaps.map(([id,h])=>id+" "+h).join(", "));
    for(const [id,gap,wide] of gaps){
      if(gap<14)failures.push(id+" leaves "+gap+"px");
      if(wide.length)failures.push(id+" exceeds measure "+wide.join(", "));
    }
    if(failures.length)throw Error(failures.join(" | "));
    fs.mkdirSync(path.dirname(dest),{recursive:true});
    await page.pdf({path:dest,format:"A4",preferCSSPageSize:true,printBackground:true,tagged:true,outline:true});
    console.log("Created",dest,"from",book.pages,"sections.");
  }finally{await browser.close()}
}

if(require.main===module){
  const file=process.argv[2]?path.resolve(process.argv[2]):defaultFile;
  if(path.extname(file).toLowerCase()!==".pdf")throw Error("Destination must end in .pdf");
  printBook(file).catch(e=>{console.error(e);process.exitCode=1});
}
module.exports={openBrowser};

