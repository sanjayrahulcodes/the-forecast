"use strict";
(async () => {
  const summary = document.getElementById("pgaSummary"), body = document.getElementById("pgaRows");
  try {
    const [a, r] = await Promise.all([fetch("/api/pga-audit"), fetch("/api/research")]);
    if (!a.ok || !r.ok) throw new Error("API unavailable");
    const audit = await a.json(), research = await r.json();
    const years = research.years.filter(x => x.model === "academy_multi");
    if (!audit.length || new Set(audit.map(x => x.season_year)).size !== audit.length) throw new Error("Invalid inventory");
    let matches = 0;
    audit.forEach(x => {
      const y = years.find(q => q.year === x.season_year);
      if (!y || !x.result_date || !x.evidence_by || !x.oscar_date || x.evidence_by >= x.oscar_date) throw new Error("Incomplete or late evidence");
      if (x.winner.trim().toLowerCase() === y.actual.trim().toLowerCase()) matches++;
      const tr = document.createElement("tr");
      [x.season_year, x.winner, y.actual, x.result_date, x.evidence_by].forEach(v => { const td = document.createElement("td"); td.textContent = v; tr.append(td); });
      const td = document.createElement("td");
      [[x.result_source_url,"PGA result"],[x.date_source_url,"PGA date"],[x.oscar_url,"Academy"]].forEach(([url,label], i) => { if (i) td.append(" / "); const link = document.createElement("a"); link.href = url; link.textContent = label; td.append(link); });
      tr.append(td); body.append(tr);
    });
    summary.textContent = `The PGA and Oscar winners matched in ${matches} of ${audit.length} audited ceremonies. This is a small, retrospective sample, not a forecast of ${matches}/${audit.length} future accuracy.`;
  } catch (e) { body.replaceChildren(); summary.textContent = "Evidence comparison unavailable. Check the inventory and research outputs."; console.error(e); }
})();
