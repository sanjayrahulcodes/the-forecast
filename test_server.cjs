const { test } = require("node:test");
const assert = require("node:assert/strict");
const { once } = require("node:events");
const path = require("node:path");
const { parseCsv } = require("./dist/csv.js");
const { createApp } = require("./dist/server.js");
test("CSV handles BOM, quotes, commas, multiline and empty fields", () => {
  const input = '\uFEFFa,b\r\n"one, two","line1\nline2 ""quoted"""\r\nx,\r\n';
  assert.deepEqual(parseCsv(input), [{a: "one, two", b: 'line1\nline2 "quoted"'}, {a: "x", b: ""}]);
});
test("CSV rejects malformed records instead of dropping them", () => {
  for (const input of ['a,b\nx', 'a,a\nx,y', 'a,b\n"unclosed', 'a,b\nx"y,z', 'a,b\n"x"oops,z']) assert.throws(() => parseCsv(input));
});
async function withServer(app, run) {
  const server = app.listen(0, "127.0.0.1");
  await once(server, "listening");
  try { await run(`http://127.0.0.1:${server.address().port}`); }
  finally { await new Promise((resolve, reject) => server.close(error => error ? reject(error) : resolve())); }
}
test("API serves generated outputs", async () => {
  await withServer(createApp(), async base => {
    for (const [route, key] of [["research", "years"]]) {
      const response = await fetch(`${base}/api/${route}`);
      assert.equal(response.status, 200);
      assert.ok((await response.json())[key].length > 0);
    }
    const response = await fetch(`${base}/api/pga-audit`);
    assert.equal(response.status, 200);
    assert.ok((await response.json()).length > 0);
  });
});
test("API reports missing outputs with 503", async () => {
  await withServer(createApp(path.join(__dirname, "__missing_fixture__")), async base => {
    for (const route of ["results", "research", "pga-audit"]) {
      const response = await fetch(`${base}/api/${route}`);
      assert.equal(response.status, 503);
      assert.ok((await response.json()).error);
    }
  });
});
