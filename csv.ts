export type Row = Record<string, string>;
export function parseCsv(source: string): Row[] {
  const input = source.replace(/^\uFEFF/, "");
  const rows: string[][] = [];
  let row: string[] = [], value = "", touched = false;
  let state: "start" | "plain" | "quoted" | "end" = "start";
  const field = () => { row.push(value); value = ""; state = "start"; };
  const record = () => { field(); if (row.length > 1 || row[0] !== "" || touched) rows.push(row); row = []; touched = false; };
  for (let i = 0; i < input.length; i++) {
    const c = input[i];
    if (state === "quoted") {
      if (c === '"') { if (input[i + 1] === '"') { value += '"'; i++; } else state = "end"; }
      else value += c;
      continue;
    }
    if (c === ",") { field(); touched = true; continue; }
    if (c === "\n" || c === "\r") { if (c === "\r" && input[i + 1] === "\n") i++; record(); continue; }
    if (state === "end") throw new Error("Unexpected character after quoted CSV field");
    if (c === '"') { if (state !== "start") throw new Error("Quote in unquoted CSV field"); state = "quoted"; touched = true; continue; }
    value += c; state = "plain"; touched = true;
  }
  if (state === "quoted") throw new Error("Unclosed CSV quote");
  if (row.length || value || touched || state === "end") record();
  const header = rows.shift();
  if (!header || header.some(h => !h) || new Set(header).size !== header.length) throw new Error("Invalid CSV header");
  if (rows.some(r => r.length !== header.length)) throw new Error("CSV field count does not match header");
  return rows.map(r => Object.fromEntries(header.map((h, i) => [h, r[i]])));
}
