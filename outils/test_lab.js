/* Test fonctionnel du Lab : assistant local, réglages, questionnaire.
 * Dépendance : jsdom (npm i jsdom). Usage :
 *   node outils/test_lab.js [dossier_du_site]
 */
const fs = require("fs");
const path = require("path");
const { JSDOM, VirtualConsole } = require(process.env.JSDOM || "jsdom");

const RACINE = process.argv[2] || path.dirname(__dirname);
const html = fs.readFileSync(path.join(RACINE, "index.html"), "utf8");
const erreurs = [];
const vc = new VirtualConsole();
vc.on("jsdomError", e => erreurs.push("jsdomError: " + (e.message || e)));
vc.on("error", (...a) => erreurs.push("console.error: " + a.join(" ")));

const dom = new JSDOM(html, {
  runScripts: "dangerously", pretendToBeVisual: true,
  url: "https://elyon.example/testy/", virtualConsole: vc,
  beforeParse(w) {
    w.ResizeObserver = class { observe() {} unobserve() {} disconnect() {} };
    w.IntersectionObserver = class { constructor(cb) { this.cb = cb } observe(el) { this.cb([{ isIntersecting: true, target: el }]) } unobserve() {} disconnect() {} };
    w.matchMedia = q => ({ matches: false, media: q, addEventListener() {}, removeEventListener() {} });
    w.scrollTo = () => {}; w.Element.prototype.scrollIntoView = function () {};
    w.SpeechSynthesisUtterance = class { constructor(t) { this.text = t } };
    const files = [];
    w.speechSynthesis = { speak(u) { files.push(u.text); }, cancel() {}, getVoices: () => [{ lang: "fr-FR" }], speaking: true };
    w.__lu = files;
    w.addEventListener("error", e => erreurs.push("onerror: " + e.message));
  }
});
const { window } = dom, d = window.document;
const wait = ms => new Promise(r => setTimeout(r, ms));
const res = [];
const chk = (ok, txt) => res.push((ok ? "  ok  " : "  ECHEC") + " " + txt);

(async () => {
  await wait(250);
  window.location.hash = "#lab"; await wait(250);

  // ---- panneau de réglages
  chk(!!d.querySelector("#ia-oug") && !!d.querySelector("#ia-prov"), "panneau « Source des réponses » présent");
  chk(d.querySelector("#ia-src").textContent === "locale", "source affichée : locale par défaut");
  d.querySelector("#ia-oug").click(); await wait(40);
  chk(d.querySelector("#ia-pan").hidden === false, "le panneau se déplie au clic");

  // ---- assistant local : plusieurs questions
  const questions = [
    ["Quel est le seuil de signification de Marriott en 2025 ?", /146,1/],
    ["Combien d’heures pour la mission Accor ?", /33\s?348/],
    ["Qui est l’associée responsable du dossier RISMA ?", /Imane Sabihi/],
    ["Quels sont les risques chez Accor ?", /redevances|fidélité|coentreprise/i],
    ["Quand seront remis les rapports Marriott ?", /2028|2029/],
    ["Compare les trois groupes", /16,6|marriott|RISMA/],
    ["Quelle est la capitale du Maroc ?", /.+/],
  ];
  for (const [q, attendu] of questions) {
    const box = d.querySelector("#ia-m"), n = box.children.length;
    d.querySelector("#ia-q").value = q;
    d.querySelector("#ia-f").dispatchEvent(new window.Event("submit", { bubbles: true, cancelable: true }));
    await wait(2600);
    const msg = [...box.children].slice(n).map(x => x.textContent).join(" | ");
    chk(attendu.test(msg), `« ${q.slice(0, 44)}… » → ${msg.slice(0, 78).replace(/\s+/g, " ")}`);
  }

  // ---- audio
  const avant = window.__lu.length;
  d.querySelector("#au-p").click(); await wait(120);
  chk(window.__lu.length > avant, "lecture à voix haute : phrase envoyée à SpeechSynthesis");

  // ---- questionnaire
  window.location.hash = "#questionnaire"; await wait(250);
  for (let i = 0; i < 10; i++) {
    const r = d.querySelector(`#q${i}-0`); if (r) { r.checked = true; }
  }
  d.querySelector("#q-go").click(); await wait(250);
  chk(/\/ 10/.test(d.querySelector("#q-sc").textContent), "score affiché : " + d.querySelector("#q-sc").textContent);
  const stock = JSON.parse(window.localStorage.getItem("elyon.quiz") || "[]");
  chk(stock.length === 1 && Array.isArray(stock[0].answers), "réponses enregistrées en localStorage");
  chk(d.querySelector("#q-st").textContent.length > 20, "statistiques rendues : " + d.querySelector("#q-st").textContent.slice(0, 70).replace(/\s+/g, " "));

  // ---- absence d'erreur
  console.log(res.join("\n"));
  console.log("\n--- erreurs ---\n" + (erreurs.length ? erreurs.slice(0, 8).join("\n") : "aucune"));
  const ko = res.filter(x => x.includes("ECHEC")).length + erreurs.length;
  console.log("\nrésultat :", ko === 0 ? "TOUT PASSE" : ko + " problème(s)");
  process.exit(ko === 0 ? 0 : 1);
})();
