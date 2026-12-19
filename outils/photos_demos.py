"""Télécharge des photos Unsplash en grande taille pour 3 sites d'exemple (hôtel de plage, bistrot, fleuriste).
Sortie : docs/demo-photos/<site>/*.jpg + credits.json. Utilise UNSPLASH_ACCESS_KEY (secret du dépôt)."""
import json, os, re, time, urllib.error, urllib.parse, urllib.request

CLE = os.environ.get("UNSPLASH_ACCESS_KEY", "").strip()
UA = "OrbeUsine/1.0 (societe.orbe@gmail.com)"
SITES = {
    "plage": [("beach hotel room linen", "landscape"), ("beach sunset wooden pier", "landscape"), ("breakfast table sea terrace", "landscape"),
              ("beach parasol sand", "landscape"), ("boutique hotel bedroom white", "landscape"), ("oyster huts harbor", "landscape"),
              ("pine forest coast dunes", "landscape"), ("sailing boat bay", "landscape"), ("seaside hotel facade", "landscape"), ("bicycle beach road", "landscape")],
    "bistrot": [("bistro interior evening", "landscape"), ("wine cellar stone vault", "landscape"), ("steak plate restaurant gourmet", "landscape"),
                ("chocolate fondant dessert", "landscape"), ("wine bar counter", "landscape"), ("chef cooking kitchen", "landscape"),
                ("restaurant table candles dinner", "landscape"), ("cheese board wine", "landscape"), ("pouring red wine glass", "landscape"), ("french bistro terrace", "landscape")],
    "fleuriste": [("florist shop storefront", "landscape"), ("peony bouquet", "landscape"), ("ranunculus flowers", "landscape"),
                  ("florist arranging bouquet hands", "landscape"), ("potted plants shelf", "landscape"), ("wedding flowers table", "landscape"),
                  ("eucalyptus greenery", "landscape"), ("flower market", "landscape"), ("tulips vase window", "landscape"), ("dried flowers wreath", "landscape")],
}

PING = [True]

def get(url, h=None):
    req = urllib.request.Request(url, headers=dict({"User-Agent": UA}, **(h or {})))
    return urllib.request.urlopen(req, timeout=40)

def main():
    print('départ', flush=True)
    if not CLE:
        raise SystemExit("pas de clé Unsplash")
    H = {"Authorization": "Client-ID " + CLE, "Accept-Version": "v1"}
    for site, reqs in SITES.items():
        d = f"docs/demo-photos/{site}"; os.makedirs(d, exist_ok=True)
        credits, vus = [], set()
        for q, ori in reqs:
            url = "https://api.unsplash.com/search/photos?per_page=12&content_filter=high&orientation=%s&query=%s" % (ori, urllib.parse.quote(q))
            res = None
            for essai in range(14):  # la clé gratuite est limitée à 50 appels par heure : on attend
                try:
                    res = json.loads(get(url, H).read().decode()).get("results") or []
                    break
                except urllib.error.HTTPError as e:
                    print("recherche refusée :", q, e.code, dict(e.headers).get("X-Ratelimit-Remaining"), e.read()[:200], flush=True)
                    if e.code in (403, 429): raise SystemExit('quota/clé refusée : arrêt')
                    break
                except Exception as e:
                    print("recherche en erreur :", q, e, flush=True); break
            if res is None: continue
            n = 0
            for p in res:
                if n >= 3: break
                if p.get("premium") or p.get("plus") or p["id"] in vus or (p.get("width") or 0) < 3000: continue
                raw = (p.get("urls") or {}).get("raw", "")
                if not raw.startswith("https://images.unsplash.com/"): continue
                vus.add(p["id"]); n += 1
                name = re.sub(r"[^a-z0-9]+", "-", q.lower()).strip("-") + f"-{n}.jpg"
                try:
                    if PING[0]:
                        try: get(p["links"]["download_location"], H).read()  # compte le téléchargement (règle Unsplash)
                        except Exception: PING[0] = False  # quota atteint : on continue sans
                    data = get(raw + ("&" if "?" in raw else "?") + "w=2200&q=80&fm=jpg&fit=max").read()
                except Exception as e:
                    print("échec", name, e); continue
                open(f"{d}/{name}", "wb").write(data)
                u = p.get("user") or {}
                credits.append({"file": name, "query": q, "alt": p.get("alt_description") or p.get("description") or "", "w": p["width"], "h": p["height"],
                                "auteur": u.get("name"), "lien": (u.get("links") or {}).get("html"), "bytes": len(data)})
                time.sleep(0.3)
            time.sleep(1)
        json.dump(credits, open(f"{d}/credits.json", "w"), ensure_ascii=False, indent=1)
        print(site, len(credits), "photos")

main()
