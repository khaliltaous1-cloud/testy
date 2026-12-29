/* Test de fumée : charge la page dans un DOM simulé, signale les erreurs JS,
 * navigue vers chaque vue et vérifie les liens de téléchargement. */
const fs = require("fs");
const path = require("path");
const { JSDOM, VirtualConsole } = require(process.env.JSDOM||"jsdom");

const RACINE = process.argv[2] || "/home/user/testy";
const html = fs.readFileSync(path.join(RACINE, "index.html"), "utf8");
const erreurs = [];

const vc = new VirtualConsole();
vc.on("jsdomError", e => erreurs.push("jsdomError: " + (e.message || e)));
vc.on("error", (...a) => erreurs.push("console.error: " + a.join(" ")));

const dom = new JSDOM(html, {
  runScripts: "dangerously",
  pretendToBeVisual: true,
  url: "https://khaliltaous1-cloud.github.io/testy/",
  virtualConsole: vc,
  beforeParse(w) {
    w.ResizeObserver = class { observe() {} unobserve() {} disconnect() {} };
    w.IntersectionObserver = class { constructor(cb) { this.cb = cb } observe(el) { this.cb([{ isIntersecting: true, target: el }]) } unobserve() {} disconnect() {} };
    w.matchMedia = w.matchMedia || (q => ({ matches: false, media: q, addEventListener() {}, removeEventListener() {}, addListener() {}, removeListener() {} }));
    w.scrollTo = () => {};
    w.Element.prototype.scrollIntoView = function () {};
    w.Element.prototype.requestFullscreen = () => Promise.resolve();
    w.SpeechSynthesisUtterance = class { constructor(t) { this.text = t } };
    w.speechSynthesis = { speak() {}, cancel() {}, getVoices: () => [], onend: null };
    w.fetch = () => Promise.resolve({ ok: true, json: async () => ({}), text: async () => "" });
    w.addEventListener("error", e => erreurs.push("window.onerror: " + e.message));
  }
});
const { window } = dom;
const d = window.document;
const wait = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  await wait(300);
  const vue = (id) => { window.location.hash = "#" + id; return wait(180) };
  const lignes = [];
  const pousse = (ok, txt) => lignes.push((ok ? "  ok  " : "  ECHEC") + " " + txt);

  // 1. accueil
  const upd = d.querySelector("#upd");
  pousse(!!upd && upd.children.length > 0, `journal « Dernières mises à jour » : ${upd ? upd.children.length + " entrées" : "introuvable"}`);
  pousse(d.querySelectorAll("#hk b").length === 4, "compteurs de l'accueil (" + d.querySelectorAll("#hk b").length + "/4)");
  pousse(d.querySelectorAll("#tape span, #tape > *").length > 0, "bandeau des cours (" + d.querySelectorAll("#tape > *").length + " éléments)");
  pousse(d.querySelectorAll("#met4 > *").length > 0, "méthode en 4 étapes (" + d.querySelectorAll("#met4 > *").length + ")");

  // 2. documents
  await vue("documents");
  const dl = [...d.querySelectorAll("a.dl, a.dli")];
  pousse(dl.length > 80, `liens de téléchargement présents : ${dl.length}`);
  const mauvais = dl.filter(a => !/^fichiers\//.test(a.getAttribute("href")));
  pousse(mauvais.length === 0, `tous les href pointent fichiers/ (hors du dossier : ${mauvais.length})`);
  const ex = dl[0];
  pousse(!!ex, "exemple : " + (ex ? ex.getAttribute("href") : "—"));

  // 3. les fichiers existent-ils sur le disque ?
  let absents = [];
  for (const a of new Set(dl.map(x => x.getAttribute("href")))) {
    if (!fs.existsSync(path.join(RACINE, decodeURIComponent(a)))) absents.push(a);
  }
  pousse(absents.length === 0, `fichiers introuvables sur le disque : ${absents.length}` + (absents.length ? " → " + absents.slice(0, 3).join(", ") : ""));

  // 4. autres vues
  for (const v of ["mission", "lab", "etats", "questionnaire", "cabinet", "comparaison", "jeu", "accor", "marriott", "risma"]) {
    await vue(v);
    const n = (d.querySelector("#view") || {}).childElementCount || 0;
    const secs = d.querySelectorAll("#view section").length;
    pousse(secs > 0, `vue #${v} rendue : ${secs} sections`);
  }

  // 5. lab : outils
  await vue("lab");
  pousse(!!d.querySelector("#ia-f"), "formulaire de l'assistant présent");
  pousse(!!d.querySelector("#st-ca"), "simulateur de crise présent");
  pousse(d.querySelectorAll("#ba-y .chip").length === 5, "baromètre : 5 exercices");
  pousse(!!d.querySelector("#au-p"), "lecture à voix haute présente");

  console.log(lignes.join("\n"));
  console.log("\n--- erreurs JavaScript ---");
  console.log(erreurs.length ? erreurs.slice(0, 12).join("\n") : "aucune");
  const ko = lignes.filter(l => l.includes("ECHEC")).length + erreurs.length;
  console.log("\nrésultat :", ko === 0 ? "TOUT PASSE" : ko + " problème(s)");
  process.exit(ko === 0 ? 0 : 1);
})();
