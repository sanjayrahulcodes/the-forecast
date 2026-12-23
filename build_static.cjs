"use strict";
const fs=require("node:fs"),path=require("node:path"),{parseCsv}=require("./dist/csv.js");
const root=__dirname, out=path.join(root,"site-build");
fs.mkdirSync(out,{recursive:true});fs.cpSync(path.join(root,"public"),out,{recursive:true});
const csv=f=>parseCsv(fs.readFileSync(path.join(root,f),"utf8"));
const j=f=>JSON.parse(fs.readFileSync(path.join(root,"research",f),"utf8"));
fs.mkdirSync(path.join(out,"api"),{recursive:true});
fs.writeFileSync(path.join(out,"api","research.json"),JSON.stringify({comparison:csv("research/comparison.csv"),years:csv("research/heldout_years.csv"),probabilities:csv("research/heldout_probabilities.csv"),nominees:csv("research/nominees.csv"),calibration:csv("research/calibration.csv"),metadata:j("metadata.json"),scenario:j("scenario_2026.json")}));
fs.writeFileSync(path.join(out,"api","pga-audit.json"),JSON.stringify(csv("sources/pga/winner_audit.csv")));
