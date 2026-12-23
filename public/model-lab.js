"use strict";
(async()=>{
const $=id=>document.getElementById(id),fmt=n=>(n*100).toFixed(1)+"%",sig=x=>Math.tanh(x),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
try{
const response=await fetch("/model-lab.json");if(!response.ok)throw new Error("Model artifact missing");const d=await response.json(),sel=$("labFilm"),slider=$("labNoms");
const linear=x=>dot(x,d.logit.weights);
const hidden=x=>d.neural.b.map((b,j)=>sig(b+x.reduce((s,z,i)=>s+(z-d.neural.mean[i])/d.neural.scale[i]*d.neural.W[i][j],0)));
const neural=x=>dot(hidden(x),d.neural.v);
function share(x, others, f){const scores=[f(x),...others.map(p=>f(p.x))],max=Math.max(...scores);return Math.exp(scores[0]-max)/scores.reduce((s,v)=>s+Math.exp(v-max),0);}
const el=(tag,atts={},val)=>{const n=document.createElementNS("http://www.w3.org/2000/svg",tag);Object.entries(atts).forEach(([k,v])=>n.setAttribute(k,v));if(val!==undefined)n.textContent=val;return n;};
function line(svg,x1,y1,x2,y2,color,width=1,opacity=1){svg.append(el("line",{x1,y1,x2,y2,stroke:color,"stroke-width":width,opacity}));}
function text(svg,x,y,val,color="#201d1a",size=12,anchor="middle"){svg.append(el("text",{x,y,fill:color,"font-size":size,"text-anchor":anchor},val));}
for(const f of d.nominees){const o=document.createElement("option");o.value=f.id;o.textContent=f.film;sel.append(o);}
const defaultFilm=d.nominees.find(f=>f.film==="Sinners")||d.nominees[0];sel.value=defaultFilm.id;
const choose=()=>d.nominees.find(f=>f.id===sel.value);
function reset(){const f=choose();slider.min=Math.max(f.x[1]+f.x[2]+f.x[3]+f.x[4]+1,f.x[0]-2);slider.min=Math.min(Number(slider.min),f.x[0]);slider.max=f.x[0]+2;slider.value=f.x[0];render();}
function render(){
const f=choose(),other=d.nominees.filter(p=>p.id!==f.id),x=[...f.x];x[0]=Number(slider.value);$("labNomsValue").value=x[0];
const lp=share(x,other,linear),np=share(x,other,neural);
$("labLogit").textContent=fmt(lp);$("labNeural").textContent=fmt(np);
$("labLinearExplain").textContent="Weighted score "+linear(x).toFixed(3)+"; compared against all "+d.nominees.length+" nominees using softmax.";
const h=hidden(x),svg=$("labNetwork");svg.replaceChildren();const ys=[34,80,126,172,218],hs=[48,100,152,204],ix=143,hx=315,ox=450;
for(let i=0;i<5;i++)for(let j=0;j<4;j++){const w=d.neural.W[i][j];line(svg,ix,ys[i],hx,hs[j],w>=0?"#742b30":"#315d43",1+Math.min(Math.abs(w)*2,4),.45);}
for(let j=0;j<4;j++)line(svg,hx,hs[j],ox,126,d.neural.v[j]>=0?"#742b30":"#315d43",1+Math.min(Math.abs(d.neural.v[j])*2,4),.65);
for(let i=0;i<5;i++){text(svg,10,ys[i]+4,d.features[i]+" = "+x[i],"#201d1a",12,"start");svg.append(el("circle",{cx:ix,cy:ys[i],r:13,fill:"#f2ece2",stroke:"#742b30"}));}
for(let j=0;j<4;j++){svg.append(el("circle",{cx:hx,cy:hs[j],r:22,fill:h[j]>=0?"#742b30":"#315d43",opacity:.75+Math.abs(h[j])*.25}));text(svg,hx,hs[j]+4,h[j].toFixed(2),"white",11);}
svg.append(el("circle",{cx:ox,cy:126,r:26,fill:"#201d1a"}));text(svg,ox,130,neural(x).toFixed(2),"white",11);text(svg,ox,168,"score","#625a52",12);
$("labActivation").textContent="Four tanh activations range from −1 to +1. Their weighted sum becomes the nominee score; softmax converts scores to shares across the ballot.";
const graph=$("labCurve");graph.replaceChildren();const lo=Number(slider.min),hi=Number(slider.max),L=49,R=650,T=18,B=230;const xp=v=>L+(v-lo)/(hi-lo)*(R-L),yp=v=>B-v*(B-T);
for(let i=0;i<=4;i++){const p=i/4;line(graph,L,yp(p),R,yp(p),"#d8d0c5");text(graph,L-8,yp(p)+4,(p*100)+"%","#625a52",11,"end");}
for(let i=lo;i<=hi;i++)text(graph,xp(i),B+20,i,"#625a52",12);
line(graph,xp(x[0]),T,xp(x[0]),B,"#201d1a",1,.6);
for(const [fn,color] of [[linear,"#742b30"],[neural,"#315d43"]]){const points=[];for(let k=0;k<=80;k++){const count=lo+(hi-lo)*k/80;points.push(xp(count)+","+yp(share([count,...x.slice(1)],other,fn)));}graph.append(el("polyline",{points:points.join(" "),fill:"none",stroke:color,"stroke-width":3}));graph.append(el("circle",{cx:xp(x[0]),cy:yp(share(x,other,fn)),r:5,fill:color,stroke:"#faf8f3","stroke-width":2}));}
text(graph,(L+R)/2,267,"Nomination count","#625a52");
}
sel.addEventListener("change",reset);slider.addEventListener("input",render);$("labReset").addEventListener("click",reset);reset();
}catch(e){$("labError").textContent="Model lab unavailable: "+e.message;console.error(e);}
})();
