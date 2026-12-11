// Le pasa a un modelo LOCAL (Ollama) el pseudocódigo que sacó REA+Ghidra y le pregunta la regla del cupón.
// Uso (dentro de gl-rea-banco): node preguntar_ollama.mjs evidencia/<decompile>.json
// Sin APIs de pago: Ollama corre en la máquina anfitriona (host.docker.internal:11434).
import { readFileSync } from "node:fs";

const MODELO = "qwen2.5-coder:7b";
const PREGUNTA = "Este es el pseudocódigo que Ghidra sacó de un manejador HTTP de un binario de Go. " +
  "¿Qué regla exacta tiene que cumplir el parámetro 'cupon' para que se aplique el descuento, " +
  "y qué descuento se aplica? Responde en español, en tres líneas como máximo.";

const d = JSON.parse(readFileSync(process.argv[2], "utf8"));
if (!d.normalized_result) { console.log("REA no devolvió pseudocódigo: " + (d.message ?? JSON.stringify(d).slice(0, 300))); process.exit(0); }
let codigo = d.normalized_result;
if (typeof codigo !== "string") codigo = codigo.pseudocode ?? JSON.stringify(codigo);
// Las cadenas de Go van pegadas en un bloque y Ghidra imprime cientos de caracteres de relleno: se recortan.
codigo = codigo.replace(/"([^"]{0,40})[^"]{200,}"\s*\/\* TRUNCATED STRING LITERAL \*\//gs, '"$1..."');
const r = await fetch("http://host.docker.internal:11434/api/generate", {
  method: "POST", headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ model: MODELO, stream: false, options: { temperature: 0, seed: 7 },
                         prompt: PREGUNTA + "\n\n```c\n" + codigo + "\n```" }),
});
console.log((await r.json()).response.trim());
