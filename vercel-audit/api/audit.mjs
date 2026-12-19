// Audit de référencement gratuit ORBE : lit la page d'accueil d'un site et vérifie ce qui aide (ou freine) sa visibilité.
// Ne mesure PAS la position exacte sur Google (impossible sans outil payant) : le dit clairement dans la réponse.
import dns from "node:dns/promises";
import net from "node:net";

const MAX = 1_500_000;
const J = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" } });

function privee(ip) {
  if (net.isIPv6(ip)) return ip === "::1" || /^(fc|fd|fe8|fe9|fea|feb)/i.test(ip) || ip.startsWith("::ffff:127.") || ip.startsWith("::ffff:10.") || ip.startsWith("::ffff:192.168.");
  const [a, b] = ip.split(".").map(Number);
  return a === 10 || a === 127 || a === 0 || (a === 172 && b >= 16 && b <= 31) || (a === 192 && b === 168) || (a === 169 && b === 254) || (a === 100 && b >= 64 && b <= 127) || a >= 224;
}
async function sure(u) {
  if (!/^https?:$/.test(u.protocol)) throw new Error("adresse");
  if (u.port && !["80", "443"].includes(u.port)) throw new Error("adresse");
  const h = u.hostname;
  if (!h.includes(".") || h.endsWith(".local") || h.endsWith(".internal")) throw new Error("adresse");
  const ips = net.isIP(h) ? [h] : (await dns.lookup(h, { all: true })).map((x) => x.address);
  if (!ips.length || ips.some(privee)) throw new Error("adresse");
}
async function lire(url, ms = 8000) {
  let cur = new URL(url), t0 = Date.now();
  for (let i = 0; i < 4; i++) {
    await sure(cur);
    const r = await fetch(cur, { redirect: "manual", signal: AbortSignal.timeout(ms), headers: { "user-agent": "Mozilla/5.0 (compatible; ORBE-Audit/1.0; +https://orbe33.com/audit)", accept: "text/html" } });
    if (r.status >= 300 && r.status < 400 && r.headers.get("location")) { cur = new URL(r.headers.get("location"), cur); continue; }
    const buf = new Uint8Array(await r.arrayBuffer());
    return { status: r.status, url: cur, ms: Date.now() - t0, html: new TextDecoder().decode(buf.slice(0, MAX)), taille: buf.length, headers: r.headers };
  }
  throw new Error("redirections");
}
const txt = (s) => (s || "").replace(/<[^>]*>/g, " ").replace(/&nbsp;/g, " ").replace(/&amp;/g, "&").replace(/\s+/g, " ").trim();

export function analyse(html, url, extra = {}) {
  const get = (re) => (html.match(re) || [])[1];
  const title = txt(get(/<title[^>]*>([\s\S]*?)<\/title>/i));
  const desc = txt(get(/<meta[^>]+name=["']description["'][^>]*content=["']([^"']*)["']/i) || get(/<meta[^>]+content=["']([^"']*)["'][^>]*name=["']description["']/i));
  const h1s = [...html.matchAll(/<h1[\s>][\s\S]*?<\/h1>/gi)].map((m) => txt(m[0]));
  const h2n = (html.match(/<h2[\s>]/gi) || []).length;
  const imgs = [...html.matchAll(/<img\b[^>]*>/gi)].map((m) => m[0]);
  const sansAlt = imgs.filter((i) => !/\balt=["'][^"']+["']/i.test(i)).length;
  const texte = txt(html.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/gi, " "));
  const mots = texte ? texte.split(" ").length : 0;
  const ld = [...html.matchAll(/<script[^>]+application\/ld\+json[^>]*>([\s\S]*?)<\/script>/gi)].map((m) => m[1]).join(" ");
  const local = /LocalBusiness|Store|Restaurant|Hotel|JewelryStore|HairSalon|Electrician|Plumber|HomeAndConstructionBusiness|ProfessionalService|"@type"\s*:\s*"[A-Za-z]*(Shop|Salon|Business)/i.test(ld);
  const noindex = /<meta[^>]+name=["']robots["'][^>]*noindex/i.test(html);
  const tel = /href=["']tel:/i.test(html);
  const adresse = /\b\d{5}\s+[A-ZÉa-zé][\wéèêï' -]{2,}/.test(texte) || /"streetAddress"/i.test(ld);
  const ville = (extra.ville || "").toLowerCase();
  const cits = [];
  const ok = (id, groupe, titre, ok, bien, mal, poids, solution) => cits.push({ id, groupe, titre, ok: !!ok, detail: ok ? bien : mal, poids, solution });

  ok("https", "Base", "Site sécurisé (https)", url.protocol === "https:", "Le site est en https.", "Le site n'est pas sécurisé : les navigateurs affichent « Non sécurisé » et Google le place moins bien.", 8, "site");
  ok("indexable", "Base", "Visible par Google", !noindex && extra.status < 400, "Rien n'empêche Google de l'afficher.", noindex ? "Le site demande à Google de ne PAS l'afficher (balise noindex). Il est invisible." : "La page répond avec une erreur : Google ne peut pas la lire.", 15, "referencement");
  ok("mobile", "Base", "Adapté au téléphone", /<meta[^>]+name=["']viewport["']/i.test(html), "Le site s'adapte à l'écran du téléphone.", "Le site n'est pas prévu pour le téléphone, or la majorité des clients cherchent depuis leur mobile.", 10, "site");
  ok("vitesse", "Base", "Chargement rapide", extra.ms < 2500 && extra.taille < 1_200_000, `Page lue en ${(extra.ms / 1000).toFixed(1)} s.`, `Page lente à répondre (${(extra.ms / 1000).toFixed(1)} s, ${(extra.taille / 1e6).toFixed(1)} Mo) : les clients partent avant d'avoir vu le site.`, 6, "site");
  ok("title", "Ce que Google affiche", "Titre de la page", title.length >= 25 && title.length <= 65, `Titre correct : « ${title} ».`, !title ? "Aucun titre : Google invente le sien." : title.length < 25 ? `Titre trop court (« ${title} »). Il doit dire votre activité et votre ville.` : `Titre trop long (${title.length} caractères) : Google le coupe.`, 12, "referencement");
  ok("ville", "Ce que Google affiche", "Activité et ville dans le titre", ville ? (title + " " + h1s.join(" ")).toLowerCase().includes(ville) : /bordeaux|gironde|m[ée]rignac|pessac|talence|arcachon|libourne|b[èe]gles|cenon|villenave/i.test(title + " " + h1s.join(" ")), "La ville apparaît dans le titre ou le titre principal.", "La ville n'apparaît ni dans le titre ni dans le titre principal : Google ne sait pas où vous êtes.", 10, "referencement");
  ok("desc", "Ce que Google affiche", "Description sous le titre", desc.length >= 70 && desc.length <= 170, "Description présente et bien dimensionnée.", !desc ? "Pas de description : Google affiche un morceau de texte au hasard." : desc.length < 70 ? "Description trop courte pour donner envie de cliquer." : "Description trop longue, elle sera coupée.", 8, "referencement");
  ok("h1", "Contenu", "Un seul titre principal", h1s.length === 1 && h1s[0].length > 5, `Titre principal : « ${h1s[0]} ».`, h1s.length === 0 ? "Aucun titre principal (H1) : Google ne comprend pas le sujet de la page." : h1s.length > 1 ? `${h1s.length} titres principaux : la page n'a pas de sujet clair.` : "Le titre principal est vide ou trop court.", 8, "referencement");
  ok("contenu", "Contenu", "Assez de texte", mots >= 250, `${mots} mots : de quoi répondre aux questions des clients.`, `Seulement ${mots} mots sur l'accueil : trop peu pour que Google comprenne ce que vous faites.`, 8, "referencement");
  ok("structure", "Contenu", "Parties bien titrées", h2n >= 3, `${h2n} sous-titres : le contenu est organisé.`, `${h2n} sous-titre(s) seulement : la page est un bloc, difficile à lire et à classer.`, 4, "referencement");
  ok("alt", "Contenu", "Images décrites", imgs.length === 0 ? false : sansAlt === 0, `${imgs.length} images, toutes décrites.`, imgs.length === 0 ? "Aucune image trouvée : un site de commerce sans photo convainc peu." : `${sansAlt} image(s) sur ${imgs.length} sans description : Google ne les comprend pas.`, 5, "site");
  ok("local", "Visibilité locale", "Fiche « commerce local » pour Google", local, "Les informations du commerce sont déclarées à Google (données structurées).", "Rien ne déclare votre commerce à Google (nom, adresse, horaires, téléphone) : vous passez à côté des résultats locaux et de Maps.", 12, "referencement");
  ok("tel", "Visibilité locale", "Téléphone cliquable", tel, "Un client peut vous appeler d'un seul toucher.", "Aucun numéro cliquable : sur mobile, le client doit recopier votre numéro.", 6, "site");
  ok("adresse", "Visibilité locale", "Adresse visible", adresse, "Une adresse est affichée.", "Aucune adresse repérée sur l'accueil : Google et les clients ne savent pas où vous trouver.", 6, "referencement");
  ok("sitemap", "Pour les moteurs de recherche", "Plan du site", extra.sitemap, "Un plan du site est présent.", "Pas de plan du site (sitemap.xml) : Google découvre vos pages plus lentement.", 4, "referencement");
  ok("canonical", "Pour les moteurs de recherche", "Adresse officielle de la page", /<link[^>]+rel=["']canonical["']/i.test(html), "Adresse officielle déclarée.", "Adresse officielle non déclarée : risque de pages en double.", 3, "referencement");
  ok("social", "Pour les moteurs de recherche", "Aperçu lors d'un partage", /property=["']og:title["']/i.test(html) && /property=["']og:image["']/i.test(html), "Un aperçu s'affiche quand on partage le lien.", "Pas d'aperçu quand on partage le lien (WhatsApp, Facebook) : moins de clics.", 3, "site");

  const total = cits.reduce((s, c) => s + c.poids, 0), gagne = cits.reduce((s, c) => s + (c.ok ? c.poids : 0), 0);
  const score = Math.round((100 * gagne) / total);
  const manques = cits.filter((c) => !c.ok);
  const parSol = { site: manques.filter((c) => c.solution === "site").length, referencement: manques.filter((c) => c.solution === "referencement").length };
  return { score, titre: title, verdicts: cits, manques: manques.length, parSolution: parSol };
}

const RATE = new Map();
async function core(req) {
  const ip = (req.headers.get("x-nf-client-connection-ip") || req.headers.get("x-forwarded-for") || "?").split(",")[0];
  const now = Date.now(), l = (RATE.get(ip) || []).filter((t) => now - t < 60000);
  if (l.length >= 8) return J({ erreur: "Trop de tests à la suite. Réessayez dans une minute." }, 429);
  l.push(now); RATE.set(ip, l); if (RATE.size > 5000) RATE.clear();
  if (req.method !== "GET") return J({ erreur: "Méthode non autorisée" }, 405);
  const q = new URL(req.url).searchParams;
  let raw = (q.get("url") || "").trim();
  if (!raw || raw.length > 300) return J({ erreur: "Indiquez l'adresse de votre site." }, 400);
  if (!/^https?:\/\//i.test(raw)) raw = "https://" + raw;
  let u;
  try { u = new URL(raw); await sure(u); } catch { return J({ erreur: "Adresse de site invalide. Exemple : www.moncommerce.fr" }, 400); }
  let page;
  try { page = await lire(u.href); } catch { return J({ erreur: "Impossible d'ouvrir ce site. Vérifiez l'adresse, ou le site est peut-être hors ligne." }, 502); }
  let sitemap = false;
  try { const s = await lire(new URL("/sitemap.xml", page.url).href, 4000); sitemap = s.status === 200 && /<urlset|<sitemapindex/i.test(s.html); } catch {}
  const res = analyse(page.html, page.url, { status: page.status, ms: page.ms, taille: page.taille, sitemap, ville: (q.get("ville") || "").slice(0, 60) });
  return J({ site: page.url.origin, ...res, limite: "Cet audit lit la page d'accueil. Il ne mesure pas votre position exacte sur Google : elle dépend de la recherche, du lieu et de la concurrence. Notre audit complet la vérifie à la main." });
}

export default async function handler(req, res) {
  const cors = { "access-control-allow-origin": "*", "access-control-allow-methods": "GET, OPTIONS", "access-control-allow-headers": "content-type" };
  if (req.method === "OPTIONS") { res.writeHead(204, cors); return res.end(); }
  try {
    const r = await core(new Request("https://audit.local" + req.url, { method: req.method, headers: { "x-forwarded-for": req.headers["x-forwarded-for"] || "?" } }));
    const body = await r.text();
    res.writeHead(r.status, { ...cors, "content-type": "application/json; charset=utf-8", "cache-control": "no-store" });
    res.end(body);
  } catch (e) { res.writeHead(500, { ...cors, "content-type": "application/json" }); res.end(JSON.stringify({ erreur: "Le test est momentanément indisponible." })); }
}
