"use strict";
const byId = id => document.getElementById(id);
const pct = v => `${(Number(v)*100).toFixed(1)}%`;
function rows(id, records, empty="No matching records.") {
 const target=byId(id); target.replaceChildren();
 if(!records.length){const tr=document.createElement("tr"),td=document.createElement("td");td.colSpan=target.closest("table").querySelectorAll("thead th").length;td.textContent=empty;tr.append(td);target.append(tr);return;}
 records.forEach(values=>{const tr=document.createElement("tr");values.forEach(value=>{const td=document.createElement("td");td.textContent=String(value);tr.append(td);});target.append(tr);});
}
async function json(url){const r=await fetch(url);if(!r.ok)throw new Error("Data unavailable");return r.json();}
async function displayResearchExtras(){
 const research=await json("/api/research"),labels={uniform:"Uniform",nomination_count:"Nomination count",academy_multi:"Academy features",neural_small:"Small neural network (exploratory)"};
 rows("comparison",research.comparison.filter(r=>labels[r.model]).map(r=>[labels[r.model],pct(r.top1),pct(r.top3),Number(r.log_loss).toFixed(3),Number(r.brier).toFixed(3)]));
 const baseline=Number(research.comparison.find(r=>r.model==="academy_multi").log_loss);rows("ablation",research.comparison.filter(r=>r.model.startsWith("without_")).map(r=>[r.model.slice(8).replaceAll("_"," "),Number(r.log_loss).toFixed(3),(Number(r.log_loss)-baseline).toFixed(3)]));
 const candidates=research.probabilities.filter(r=>r.year==="2026"&&r.model==="academy_multi"),film=byId("film"),delta=byId("delta");
 candidates.forEach(r=>{const option=document.createElement("option");option.value=r.FilmId;option.textContent=r.Film;film.append(option);});
 function update(){const r=candidates.find(x=>x.FilmId===film.value);if(!r)return;const p=Number(r.probability),d=Number(delta.value),factor=Math.exp(Number(research.scenario.nominations)*d),adjusted=p*factor/(1-p+p*factor);byId("deltaValue").textContent=d>0?`+${d}`:String(d);byId("scenario").textContent=`${r.Film}: ${pct(p)} baseline → ${pct(adjusted)} scenario`;}
 film.addEventListener("change",update);delta.addEventListener("input",update);update();
}
displayResearchExtras().catch(()=>{rows("comparison",[],"Evaluation data unavailable.");rows("ablation",[],"Evaluation data unavailable.");byId("scenario").textContent="Data unavailable.";});
