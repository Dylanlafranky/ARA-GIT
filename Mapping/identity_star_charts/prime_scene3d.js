/* Offline orthographic 3D scene. World Y is up; rotation changes only the camera.
   No network, external dependencies, data generation, or scientific inference. */
function createPrimeScene(canvas, labelLayer, onNode, onEdge, onCamera) {
  const ctx=canvas.getContext('2d'), buttons=new Map();
  let nodes=[],edges=[],selected='',kind='node',center={x:0,y:0,z:0},radius=450;
  let yaw=-.55,pitch=.22,magnification=1,panX=0,panY=0,pointer=null,projected=[],segments=[];
  const palette={exact:'#80c7fa',observed:'#7edac4',mixed:'#f6c276',open:'#cbb5f9'};
  let width=700,height=590,unit=1;
  function project(v){
    const x=v.x-center.x,y=v.y-center.y,z=v.z-center.z;
    const rx=x*Math.cos(yaw)+z*Math.sin(yaw),rz=-x*Math.sin(yaw)+z*Math.cos(yaw);
    const ry=y*Math.cos(pitch)-rz*Math.sin(pitch),depth=y*Math.sin(pitch)+rz*Math.cos(pitch);
    return {x:width/2+rx*unit+panX,y:height/2-ry*unit+panY,depth};
  }
  function stroke3(points,color,lineWidth=1,dash=[]){
    if(!points.length)return;ctx.beginPath();points.forEach((v,i)=>{const p=project(v);i?ctx.lineTo(p.x,p.y):ctx.moveTo(p.x,p.y);});
    ctx.strokeStyle=color;ctx.lineWidth=lineWidth;ctx.setLineDash(dash);ctx.stroke();ctx.setLineDash([]);
  }
  function guides(){
    if(!nodes.length)return;
    const low=Math.min(...nodes.map(n=>n.world.y)),high=Math.max(...nodes.map(n=>n.world.y));
    const span=Math.max(160,Math.min(520,radius*.8));
    for(const y of [...new Set([low,160,high])]){
      const corners=[[-1,-1],[1,-1],[1,1],[-1,1],[-1,-1]].map(([x,z])=>({x:center.x+x*span,y,z:center.z+z*span}));
      stroke3(corners,'#55788c45',1);
    }
    // A fixed world-up glyph makes camera rotation distinct from rung movement.
    const up=project({x:center.x,y:center.y+75,z:center.z}),origin=project(center);
    const dx=up.x-origin.x,dy=up.y-origin.y,len=Math.hypot(dx,dy)||1;
    ctx.strokeStyle='#afc0ce';ctx.lineWidth=1.5;ctx.beginPath();ctx.moveTo(34,height-35);ctx.lineTo(34+dx/len*42,height-35+dy/len*42);ctx.stroke();
    ctx.fillStyle='#afc0ce';ctx.font='12px system-ui';ctx.fillText('World up · parent',49,height-67);
  }
  function sphere(n,p,active){
    const r=Math.max(12,Math.min(28,25*unit)),color=palette[n.status];p.r=r;
    const gradient=ctx.createRadialGradient(p.x-r*.35,p.y-r*.45,1,p.x,p.y,r);
    gradient.addColorStop(0,active?'#44677c':'#314d61');gradient.addColorStop(1,'#11232f');
    ctx.beginPath();ctx.arc(p.x,p.y,r,0,Math.PI*2);ctx.fillStyle=gradient;ctx.fill();ctx.strokeStyle=active?'#edf3f5':color;ctx.lineWidth=active?2.2:1;ctx.stroke();
    // Great circles project from world geometry and rotate with the scene.
    for(let plane=0;plane<3;plane++){
      const points=[];const wr=r/unit;
      for(let i=0;i<=48;i++){const a=2*Math.PI*i/48,c=Math.cos(a)*wr,s=Math.sin(a)*wr;points.push({x:n.world.x+(plane===1?0:c),y:n.world.y+(plane===0?0:s),z:n.world.z+(plane===0?s:plane===1?c:0)});}
      stroke3(points,color+'70',.7);
    }
    ctx.beginPath();ctx.arc(p.x,p.y,3.5,0,Math.PI*2);ctx.fillStyle=color;ctx.fill();
  }
  function overlaps(a,b){return a.x<b.x+b.w+5&&a.x+a.w+5>b.x&&a.y<b.y+b.h+4&&a.y+a.h+4>b.y;}
  function labels(){
    const occupied=[];
    // Selected label has first choice; others move to avoid covering one another.
    const order=[...projected].sort((a,b)=>(b.n.id===selected)-(a.n.id===selected)||b.depth-a.depth);
    for(const p of order){const button=buttons.get(p.n.id);button.hidden=false;button.classList.toggle('is-selected',kind==='node'&&selected===p.n.id);
      const bw=button.offsetWidth||145,bh=button.offsetHeight||32;
      const tries=[[0,p.r+9],[0,-p.r-bh-8],[p.r+bw/2+8,-bh/2],[-p.r-bw/2-8,-bh/2]];
      for(let row=1;row<=10;row++)for(const side of [1,-1])for(const col of [0,1,-1,2,-2])tries.push([col*(bw+12),side*(p.r+row*(bh+8))-(side<0?bh:0)]);
      let best=null,bestScore=Infinity;
      for(const [ox,oy] of tries){let b={x:Math.max(5,Math.min(width-bw-5,p.x-bw/2+ox)),y:Math.max(5,Math.min(height-bh-7,p.y+oy)),w:bw,h:bh};
        const collisions=occupied.filter(o=>overlaps(b,o)).length;
        const score=collisions*10000+Math.hypot(b.x+bw/2-p.x,b.y+bh/2-p.y);
        if(score<bestScore){bestScore=score;best=b;}}
      occupied.push(best);button.style.left=best.x+'px';button.style.top=best.y+'px';button.style.zIndex=p.n.id===selected?30:10;
      ctx.strokeStyle='#67839570';ctx.lineWidth=.8;ctx.beginPath();ctx.moveTo(p.x,p.y+p.r);ctx.lineTo(best.x+best.w/2,best.y+best.h/2);ctx.stroke();
    }
  }
  function draw(){
    const rect=canvas.getBoundingClientRect();if(!rect.width||!rect.height)return;
    width=rect.width;height=rect.height;const dpr=Math.min(window.devicePixelRatio||1,2);
    if(canvas.width!==Math.round(width*dpr)||canvas.height!==Math.round(height*dpr)){canvas.width=Math.round(width*dpr);canvas.height=Math.round(height*dpr);}
    ctx.setTransform(dpr,0,0,dpr,0,0);ctx.clearRect(0,0,width,height);
    unit=Math.min(width-110,height-135)/(2*Math.max(radius,130))*magnification;
    guides();projected=nodes.map(n=>({...project(n.world),n})).sort((a,b)=>a.depth-b.depth);
    const points=Object.fromEntries(projected.map(p=>[p.n.id,p]));segments=[];
    for(const e of edges){const a=points[e.a],b=points[e.b];if(!a||!b)continue;
      const active=kind==='edge'?e.id===selected:e.a===selected||e.b===selected;
      ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.lineWidth=active?2:1;
      ctx.strokeStyle=active?'#91decd':e.kind==='hypothesis'?'#cbb5f980':'#7390a175';ctx.setLineDash(e.kind==='hypothesis'?[7,6]:e.kind==='interpretation'?[2,6]:[]);ctx.stroke();ctx.setLineDash([]);
      segments.push({a,b,e});
    }
    projected.forEach(p=>sphere(p.n,p,kind==='node'&&selected===p.n.id));labels();
    canvas.dataset.yaw=yaw.toFixed(5);canvas.dataset.pitch=pitch.toFixed(5);canvas.dataset.zoom=magnification.toFixed(3);
    canvas.dataset.projected=JSON.stringify(projected.map(p=>({id:p.n.id,x:Math.round(p.x),y:Math.round(p.y)})));
    onCamera(`Rotation ${Math.round(yaw*180/Math.PI)}° · tilt ${Math.round(pitch*180/Math.PI)}°`);
  }
  function fit(){
    if(!nodes.length)return;
    center={};for(const axis of ['x','y','z'])center[axis]=(Math.min(...nodes.map(n=>n.world[axis]))+Math.max(...nodes.map(n=>n.world[axis])))/2;
    radius=Math.max(160,...nodes.map(n=>Math.hypot(n.world.x-center.x,n.world.y-center.y,n.world.z-center.z)))+45;
    magnification=1;panX=panY=0;draw();
  }
  function orbit(dx,dy){yaw+=dx;pitch=Math.max(-1.3,Math.min(1.3,pitch+dy));draw();}
  function zoom(f){magnification=Math.max(.35,Math.min(4,magnification*f));draw();}
  function pick(x,y){
    for(const p of [...projected].reverse())if(Math.hypot(p.x-x,p.y-y)<Math.max(p.r,19)){onNode(p.n.id);return;}
    let closest=null,distance=8;
    for(const s of segments){const dx=s.b.x-s.a.x,dy=s.b.y-s.a.y,l=dx*dx+dy*dy||1,t=Math.max(0,Math.min(1,((x-s.a.x)*dx+(y-s.a.y)*dy)/l));const d=Math.hypot(x-s.a.x-t*dx,y-s.a.y-t*dy);if(d<distance){distance=d;closest=s.e.id;}}
    if(closest)onEdge(closest);
  }
  canvas.addEventListener('pointerdown',e=>{pointer={id:e.pointerId,x:e.clientX,y:e.clientY,firstX:e.clientX,firstY:e.clientY,moved:false};canvas.setPointerCapture(e.pointerId);});
  canvas.addEventListener('pointermove',e=>{if(!pointer||e.pointerId!==pointer.id)return;const dx=e.clientX-pointer.x,dy=e.clientY-pointer.y;pointer.moved ||= Math.hypot(e.clientX-pointer.firstX,e.clientY-pointer.firstY)>4;pointer.x=e.clientX;pointer.y=e.clientY;if(pointer.moved){if(e.shiftKey){panX+=dx;panY+=dy;draw();}else orbit(dx*.008,dy*.006);}});
  canvas.addEventListener('pointerup',e=>{if(!pointer)return;const tap=!pointer.moved;pointer=null;if(tap){const rect=canvas.getBoundingClientRect();pick(e.clientX-rect.left,e.clientY-rect.top);}});
  canvas.addEventListener('pointercancel',()=>{pointer=null;});
  canvas.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(-e.deltaY*.001));},{passive:false});
  return {
    setData(ns,es,k,id){nodes=ns;edges=es;kind=k;selected=id;const ids=new Set(ns.map(n=>n.id));
      for(const [key,button] of buttons)if(!ids.has(key)){button.remove();buttons.delete(key);}
      for(const n of nodes)if(!buttons.has(n.id)){const b=document.createElement('button');b.className='label3d';b.textContent=n.label;b.setAttribute('aria-label','Open '+n.label+' in 3D');b.addEventListener('click',()=>onNode(n.id));labelLayer.appendChild(b);buttons.set(n.id,b);}
    },draw,fit,orbit,zoom,
    home(){yaw=-.55;pitch=.22;fit();},
    front(){yaw=0;pitch=0;fit();},
    top(){yaw=0;pitch=1.3;fit();},
  };
}
