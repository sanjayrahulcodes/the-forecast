import express from "express";
import { readFileSync } from "node:fs";
import path from "node:path";
import { parseCsv } from "./csv";
export function createApp(root = path.resolve(__dirname, "..")) {
const app = express();
const csv = (file: string) => parseCsv(readFileSync(path.join(root, file), "utf8"));
app.disable("x-powered-by");
app.get("/api/results", (_req, res) => {
  try {
    res.set("Cache-Control", "no-store").json({
      forecast: csv("forecast_2027.csv"),
      hindcasts: csv("hindcasts.csv"),
      metrics: csv("metrics.csv"),
      metadata: JSON.parse(readFileSync(path.join(root, "run_metadata.json"), "utf8"))
    });
  } catch (error) {
    console.error(error);
    res.status(503).json({ error: "Forecast data unavailable. Run predictor.py first." });
  }
});
app.use(express.static(path.join(root, "public")));



app.get("/api/research", (_req, res) => {
  try {
    const json = (f: string) => JSON.parse(readFileSync(path.join(root, "research", f), "utf8"));
    res.set("Cache-Control", "no-store").json({ comparison: csv("research/comparison.csv"), years: csv("research/heldout_years.csv"), probabilities: csv("research/heldout_probabilities.csv"), nominees: csv("research/nominees.csv"), calibration: csv("research/calibration.csv"), metadata: json("metadata.json"), scenario: json("scenario_2026.json") });
  } catch (error) {
    console.error(error);
    res.status(503).json({ error: "Research outputs unavailable. Run nominee_model.py first." });
  }
});
app.get("/api/pga-audit", (_req, res) => { try { res.set("Cache-Control", "no-store").json(csv("sources/pga/winner_audit.csv")); } catch (error) { console.error(error); res.status(503).json({ error: "PGA evidence inventory unavailable." }); } });

return app;
}
export const app = createApp();
const port = Number(process.env.PORT) || 3000;
const host = process.env.HOST || "127.0.0.1";
if (require.main === module) app.listen(port, host, () => console.log(`Forecast site: http://${host}:${port}`));


