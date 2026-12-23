"use strict";
(async()=>{
 const $=id=>document.getElementById(id), pct=n=>`${(Number(n)*100).toFixed(1)}%`;
 function table(id,data,renderer){const target=$(id);target.replaceChildren();if(!data.length){const tr=document.createElement("tr"),td=document.createElement("td");td.colSpan=target.closest("table").querySelectorAll("thead th").length;td.textContent="No matching records.";tr.append(td);target.append(tr);return;}data.forEach(item=>{const tr=document.createElement("tr");renderer(item).forEach(v=>{const td=document.createElement("td");if(v instanceof Node)td.append(v);else td.textContent=v;tr.append(td);});target.append(tr);});}
 const tag=(name,txt,cls)=>{const e=document.createElement(name);e.textContent=txt;if(cls)e.className=cls;return e;};
 function prob(n){const p=Number(n),el=tag("div","","prob"),track=tag("span","","prob-track"),fill=tag("span","","prob-fill");fill.style.width=`${Math.max(0,Math.min(100,p*100))}%`;track.setAttribute("aria-hidden","true");track.append(fill);el.append(tag("strong",pct(p)),track);return el;}
 try{
 const response=await fetch("/api/research");if(!response.ok)throw new Error("Unavailable");const data=await response.json();
 const years=data.years.filter(r=>r.model==="academy_multi").sort((a,b)=>Number(a.year)-Number(b.year)),probs=data.probabilities.filter(r=>r.model==="academy_multi");if(!years.length)throw new Error("No years");
 const correct=years.filter(r=>Number(r.top1)===1).length,top3=years.filter(r=>Number(r.top3)===1).length;
 $("statTop1").textContent=`${correct}/${years.length}`;$("statTop3").textContent=`${top3}/${years.length}`;$("statYears").textContent=years.length;
 $("homeSummary").textContent=`Academy-feature model, ${years[0].year}–${years.at(-1).year}: retrospective tests using earlier ceremonies only. The sample is small.`;
 table("calibration",data.calibration,r=>[r.bin,r.n,pct(r.predicted),pct(r.observed)]);const ci=data.metadata.bootstrap_top1_95;$("uncertainty").textContent=`Ceremony-bootstrap 95% interval for top-1: ${pct(ci[0])} to ${pct(ci[1])}. With only ${years.length} years, this interval is unstable.`;
 const pickProbability=y=>probs.find(p=>p.year===y.year&&p.Film===y.pick);
 function showDetail(){const year=$("yearDetail").value;const nominees=probs.filter(p=>p.year===year).sort((a,b)=>Number(b.probability)-Number(a.probability));$("detailCaption").textContent=`${year}: estimated shares across the official nominees. They sum to 100%, but calibration is not established.`;table("detailRows",nominees,p=>[p.Film,prob(p.probability),Number(p.winner)===1?tag("span","Winner","status-correct"):"Nominee"]);}
 function showYears(){const f=$("yearFilter").value;const selected=years.filter(y=>f==="all"||(f==="correct"?Number(y.top1)===1:Number(y.top1)===0));table("years",selected,y=>{const button=tag("button",y.year,"year-button");button.type="button";button.setAttribute("aria-label",`Inspect ${y.year} nominees`);button.addEventListener("click",()=>{$("yearDetail").value=y.year;showDetail();$("ballot").scrollIntoView({block:"start"});$("yearDetail").focus({preventScroll:true});});return [button,y.pick,y.actual,pickProbability(y)?pct(pickProbability(y).probability):"Unavailable",Number(y.top1)===1?tag("span","✓ Correct","status-correct"):tag("span","× Missed","status-missed"),y.rank];});}
 years.forEach(y=>{const o=document.createElement("option");o.value=y.year;o.textContent=y.year;$("yearDetail").append(o);});$("yearDetail").value=years.at(-1).year;
 $("yearDetail").addEventListener("change",showDetail);$("yearFilter").addEventListener("change",showYears);showYears();showDetail();
 const last=years.at(-1),pick=pickProbability(last);$("example").textContent=pick?`In the ${last.year} held-out simulation, ${last.pick} received ${pct(pick.probability)} of the model's probability across that ballot. The actual winner was ${last.actual}.`:"Example unavailable.";
 }catch(e){$("homeSummary").textContent="Evaluation data unavailable. Check the local API and generated research outputs.";$("example").textContent="Example unavailable.";table("years",[],()=>[]);console.error(e);}
})();
