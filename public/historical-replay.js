"use strict";
(async()=>{
const $=id=>document.getElementById(id),button=$("replayPredict"),select=$("replayYear"),out=$("replayOutput"),status=$("replayStatus");
const sleep=()=>new Promise(resolve=>setTimeout(resolve,matchMedia("(prefers-reduced-motion: reduce)").matches?0:180));
const setStep=(n,txt)=>{$("replayStep"+n).classList.add("done");status.textContent=txt;};
const clear=()=>{out.hidden=true;for(let n=1;n<=4;n++)$("replayStep"+n).classList.remove("done");status.textContent="Ready to predict "+select.value+".";};
const td=(tr,value)=>{const cell=document.createElement("td");cell.textContent=value;tr.append(cell);return cell;};
try{const response=await fetch("/historical-replay.json");if(!response.ok)throw new Error("Replay data unavailable");const data=await response.json();select.replaceChildren();data.years.forEach(y=>{const opt=document.createElement("option");opt.value=y.year;opt.textContent=y.year;select.append(opt)});select.value="2026";button.disabled=false;clear();select.addEventListener("change",clear);
button.addEventListener("click",async()=>{button.disabled=true;select.disabled=true;clear();try{
const y=data.years.find(a=>a.year===Number(select.value));if(!y||y.train_through>=y.year)throw new Error("Training cutoff invalid");
setStep(1,"Loaded model fitted on "+y.training_ceremonies+" ceremonies ("+y.train_from+"–"+y.train_through+") and "+y.ballot.length+" official nominees.");await sleep();
const scored=y.ballot.map(f=>({...f,score:f.x.reduce((sum,v,i)=>sum+v*y.weights[i],0)}));setStep(2,"Calculated weighted nomination features for every nominee; no winner labels used.");await sleep();
const max=Math.max(...scored.map(f=>f.score)),den=scored.reduce((sum,f)=>sum+Math.exp(f.score-max),0);scored.forEach(f=>f.p=Math.exp(f.score-max)/den);scored.sort((a,b)=>b.p-a.p||(a.id<b.id?-1:a.id>b.id?1:0));
const pick=scored[0];$("replayPick").textContent=pick.film;$("replayPickProbability").textContent=(pick.p*100).toFixed(1)+"% of model probability";
setStep(3,"Softmax normalized the "+scored.length+" scores and produced the ranked ballot.");await sleep();
const actual=scored.find(f=>f.id===y.actual_id);if(!actual)throw new Error("Winner label missing");const rank=scored.indexOf(actual)+1;
$("replayActual").textContent=actual.film;$("replayVerdict").textContent=rank===1?"✓ Correct prediction":"× Missed: actual winner ranked #"+rank;$("replayVerdict").className=rank===1?"status-correct":"status-missed";
const features=$("replayFeatures");features.replaceChildren();data.features.forEach((f,i)=>{const tr=document.createElement("tr");[f,pick.x[i],y.weights[i].toFixed(3),(pick.x[i]*y.weights[i]).toFixed(3)].forEach(v=>td(tr,v));features.append(tr)});
$("replayScore").textContent="Total weighted score: "+pick.score.toFixed(3);
const table=$("replayRows");table.replaceChildren();scored.forEach((f,i)=>{const tr=document.createElement("tr");td(tr,i+1);td(tr,f.film);const c=document.createElement("td"),bar=document.createElement("div"),track=document.createElement("span"),fill=document.createElement("span"),val=document.createElement("strong");bar.className="prob";track.className="prob-track";fill.className="prob-fill";fill.style.width=(f.p*100)+"%";val.textContent=(f.p*100).toFixed(1)+"%";track.append(fill);bar.append(val,track);c.append(bar);tr.append(c);td(tr,f.id===y.actual_id?"Actual winner":"Nominee");table.append(tr)});
out.hidden=false;setStep(4,"Checked the actual result only after ranking. "+(rank===1?"Prediction correct.":"Prediction missed."));}catch(e){status.textContent="Replay error: "+e.message;}finally{button.disabled=false;select.disabled=false;}});
}catch(e){status.textContent="Replay data unavailable.";console.error(e);}
})();
