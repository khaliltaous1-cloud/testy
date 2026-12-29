/* Extrait les données embarquées dans index.html (const C, PLANS, MAN…) et les
 * écrit dans outils/donnees_site.json pour la génération des documents.
 * Usage : node outils/extraire_donnees.js [chemin/vers/index.html] [sortie.json]
 */
const fs = require("fs");
const path = require("path");

const IN = process.argv[2] || path.join(__dirname, "..", "index.html");
const OUT = process.argv[3] || path.join(__dirname, "donnees_site.json");
const src = fs.readFileSync(IN, "utf8");

/* Retourne le texte de l'instruction `const NOM=…;`, en ignorant les crochets
 * situés dans les chaînes, gabarits (`${}`), commentaires, etc. */
function grab(name) {
  const key = "\nconst " + name + "=";
  const s = src.indexOf(key);
  if (s < 0) throw new Error("const introuvable : " + name);
  const st = [{ k: "code" }];
  let i = s + key.length;
  while (i < src.length) {
    const c = src[i], n = src[i + 1], top = st[st.length - 1];
    if (top.k === "str") { if (c === "\\") { i += 2; continue; } if (c === top.q) st.pop(); i++; continue; }
    if (top.k === "line") { if (c === "\n") st.pop(); i++; continue; }
    if (top.k === "block") { if (c === "*" && n === "/") { st.pop(); i += 2; continue; } i++; continue; }
    if (top.k === "tpl") {
      if (c === "\\") { i += 2; continue; }
      if (c === "`") { st.pop(); i++; continue; }
      if (c === "$" && n === "{") { st.push({ k: "code" }); i += 2; continue; }
      i++; continue;
    }
    if (c === "/" && n === "/") { st.push({ k: "line" }); i += 2; continue; }
    if (c === "/" && n === "*") { st.push({ k: "block" }); i += 2; continue; }
    if (c === '"' || c === "'") { st.push({ k: "str", q: c }); i++; continue; }
    if (c === "`") { st.push({ k: "tpl" }); i++; continue; }
    if (c === "{") { st.push({ k: "open" }); i++; continue; }
    if (c === "[" || c === "(") { st.push({ k: "open" }); i++; continue; }
    if (c === "}") {
      if (st.length > 2 && top.k === "code" && st[st.length - 2].k === "tpl") { st.pop(); i++; continue; }
      if (top.k === "open") st.pop();
      i++; continue;
    }
    if (c === "]" || c === ")") { if (top.k === "open") st.pop(); i++; continue; }
    if (c === ";" && st.length === 1) return src.slice(s + key.length, i);
    i++;
  }
  throw new Error("instruction non terminée : " + name);
}

const NAMES = ["fr", "pct", "neg", "Y", "DOCS_BASE", "XL", "PH", "C", "ORD", "PLANS",
  "LIM", "ATT", "MAN", "ASSET", "DTITLE", "SEUPCT", "PROF", "QUOTES", "EFSRC",
  "EFREAD", "CASES", "OPT", "BRIEF", "IAR"];

const code = NAMES.map(n => "const " + n + "=" + grab(n) + ";").join("\n");
const api = new Function(code + "\nreturn {" + NAMES.join(",") + "};")();

fs.writeFileSync(OUT, JSON.stringify({
  Y: api.Y, DOCS_BASE: api.DOCS_BASE, XL: api.XL, PH: api.PH, ORD: api.ORD, C: api.C,
  PLANS: api.PLANS, LIM: api.LIM, ATT: api.ATT, MAN: api.MAN, ASSET: api.ASSET,
  DTITLE: api.DTITLE, SEUPCT: api.SEUPCT, PROF: api.PROF, QUOTES: api.QUOTES,
  EFSRC: api.EFSRC, EFREAD: api.EFREAD, CASES: api.CASES, BRIEF: api.BRIEF, IAR: api.IAR
}, null, 1));

console.log("OK →", OUT);
console.log("  sociétés :", api.ORD.join(", "));
console.log("  MAN      :", Object.keys(api.MAN).map(k => k + "=" + api.MAN[k].length).join(" "));
console.log("  BRIEF    :", String(api.BRIEF).length, "caractères");
