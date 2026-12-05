// navegador.js — golandia 1024. El MISMO recorrido en Chromium sin ventana (Playwright) para /alpine/, /htmx/ y /datastar/:
//   1. 10 cargas en frío (contexto nuevo, sin caché): peticiones, bytes transferidos (CDP encodedDataLength), bytes de JS,
//      DOMContentLoaded y load.
//   2. 3 vueltas de interacción en la misma página: escribir «http-cl» letra a letra (cada letra: desde el evento input hasta que
//      #resultados tiene data-q igual al texto) y agregar 20 tareas (desde el submit hasta que #tareas tiene data-n = k).
//      Se cuentan las peticiones y los bytes de cada bloque.
//   3. El texto final de #resultados y #tareas, para comprobar que las tres páginas muestran lo mismo.
// Uso: node navegador.js http://127.0.0.1:18090 salida.json alpine,htmx,datastar
const PW = ["playwright"];
let chromium = null;
for (const p of PW) { try { chromium = require(p).chromium; break; } catch (e) {} }
if (!chromium) { console.error("sin Playwright"); process.exit(2); }
const fs = require("fs");

const [base, salida, ordenArg] = process.argv.slice(2);
const orden = (ordenArg || "alpine,htmx,datastar").split(",");
const CARGAS = 10, VUELTAS = 3, TEXTO = "http-cl", TAREAS = 20;

async function red(cdp) {
  const r = { peticiones: 0, bytes: 0, js: 0, porUrl: {} };
  const tipo = {};
  cdp.on("Network.responseReceived", (e) => { tipo[e.requestId] = e.response.mimeType; });
  cdp.on("Network.loadingFinished", (e) => {
    r.peticiones++; r.bytes += e.encodedDataLength;
    if ((tipo[e.requestId] || "").includes("javascript")) r.js += e.encodedDataLength;
  });
  await cdp.send("Network.enable");
  await cdp.send("Network.setCacheDisabled", { cacheDisabled: true });
  return r;
}

function corte(r) { return { peticiones: r.peticiones, bytes: r.bytes, js: r.js }; }
function resta(a, b) { return { peticiones: a.peticiones - b.peticiones, bytes: a.bytes - b.bytes }; }

(async () => {
  const nav = await chromium.launch({ headless: true });
  const R = { version: nav.version(), paginas: {} };
  for (const pag of orden) {
    const url = `${base}/${pag}/`;
    const P = { cargas: [], vueltas: [] };
    for (let i = 0; i < CARGAS; i++) {
      const ctx = await nav.newContext();
      const page = await ctx.newPage();
      const cdp = await ctx.newCDPSession(page);
      const r = await red(cdp);
      await page.goto(url, { waitUntil: "load" });
      await page.waitForTimeout(300);
      const t = await page.evaluate(() => {
        const n = performance.getEntriesByType("navigation")[0];
        return { dcl: n.domContentLoadedEventEnd, load: n.loadEventEnd };
      });
      P.cargas.push({ ...corte(r), ...t });
      await ctx.close();
    }
    for (let v = 1; v <= VUELTAS; v++) {
      await fetch(`${base}/reset`, { method: "POST" });
      const ctx = await nav.newContext();
      const page = await ctx.newPage();
      const cdp = await ctx.newCDPSession(page);
      const r = await red(cdp);
      await page.goto(url, { waitUntil: "load" });
      await page.waitForTimeout(500);
      const r0 = corte(r);
      const letras = [];
      for (let k = 1; k <= TEXTO.length; k++) {
        const q = TEXTO.slice(0, k);
        const ms = await page.evaluate((q) => new Promise((ok, mal) => {
          const inp = document.getElementById("q");
          const listo = () => document.getElementById("resultados")?.getAttribute("data-q") === q;
          const t0 = performance.now();
          const obs = new MutationObserver(() => { if (listo()) { obs.disconnect(); ok(performance.now() - t0); } });
          obs.observe(document.body, { subtree: true, childList: true, attributes: true });
          inp.value = q;
          inp.dispatchEvent(new Event("input", { bubbles: true }));
          setTimeout(() => { obs.disconnect(); mal(new Error("sin respuesta para " + q)); }, 10000);
        }), q);
        letras.push(ms);
      }
      await page.waitForTimeout(300);  // Datastar parchea el DOM antes de cerrar el stream SSE: que llegue su loadingFinished
      const r1 = corte(r);
      const tareas = [];
      for (let k = 1; k <= TAREAS; k++) {
        const txt = `tarea ${String(k).padStart(2, "0")} de la vuelta ${v}`;
        const ms = await page.evaluate(([txt, k]) => new Promise((ok, mal) => {
          const inp = document.getElementById("texto");
          const listo = () => document.getElementById("tareas")?.getAttribute("data-n") === String(k);
          inp.value = txt;
          inp.dispatchEvent(new Event("input", { bubbles: true }));
          const t0 = performance.now();
          const obs = new MutationObserver(() => { if (listo()) { obs.disconnect(); ok(performance.now() - t0); } });
          obs.observe(document.body, { subtree: true, childList: true, attributes: true });
          inp.form.requestSubmit();
          setTimeout(() => { obs.disconnect(); mal(new Error("sin respuesta para la tarea " + k)); }, 10000);
        }), [txt, k]);
        tareas.push(ms);
      }
      await page.waitForTimeout(300);  // Datastar parchea el DOM antes de cerrar el stream SSE: que llegue su loadingFinished
      const r2 = corte(r);
      const fin = await page.evaluate(() => ({
        resultados: document.getElementById("resultados").textContent.replace(/\s+/g, " ").trim(),
        tareas: [...document.querySelectorAll("#tareas li")].map((li) => li.textContent.trim()),
        texto: document.getElementById("texto").value,
      }));
      P.vueltas.push({ letras, tareas, red_busqueda: resta(r1, r0), red_tareas: resta(r2, r1), fin });
      await ctx.close();
    }
    R.paginas[pag] = P;
  }
  await nav.close();
  fs.writeFileSync(salida, JSON.stringify(R, null, 1));
  console.log("OK " + salida);
})().catch((e) => { console.error("ERROR " + (e.stack || e)); process.exit(1); });
