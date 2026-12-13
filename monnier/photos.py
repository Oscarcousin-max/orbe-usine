"""Récolte de photos d'illustration (menuiserie) pour les versions Monnier. Rapport : docs/monnier/photos/liste.json"""
import json, sys, time, urllib.request, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import photos
OUT = pathlib.Path("docs/monnier/photos"); OUT.mkdir(parents=True, exist_ok=True)
REQ = {"atelier": "woodworking workshop", "rabot": "hand plane wood", "portrait": "carpenter at work", "cuisine": "wooden kitchen interior",
       "cuisine2": "oak kitchen modern", "dressing": "wooden wardrobe closet", "biblio": "built in bookshelves", "escalier": "wooden staircase interior",
       "porte": "wooden front door", "fenetre": "wooden window frame", "table": "solid wood table", "parquet": "herringbone parquet floor",
       "bois": "oak wood texture", "outils": "carpentry tools bench", "facade": "bordeaux stone building door", "pose": "carpenter installing",
       "salon": "interior wood shelving living room", "scierie": "lumber planks stack"}
liste = []
for nom, q in REQ.items():
    res = []
    for f in (photos._pexels, photos._unsplash, photos._openverse, photos._commons):
        try: res += f(q)
        except Exception as e: print(f.__name__, e)
        if len(res) >= 5: break
    print(nom, len(res))
    n = 0
    for p in res:
        if n >= 5: break
        try:
            r = urllib.request.urlopen(urllib.request.Request(p["src"], headers={"User-Agent": photos.NAVIGATEUR}), timeout=30).read()
            if not 20_000 < len(r) < 9_000_000: continue
            from PIL import Image
            import io
            im = Image.open(io.BytesIO(r)).convert("RGB"); im.thumbnail((1800, 1800))
            n += 1; fn = "%s-%d.jpg" % (nom, n); im.save(OUT / fn, quality=80)
            liste.append({"f": fn, "auteur": p["auteur"], "lien": p["lien"], "source": p["source"], "w": im.width, "h": im.height})
        except Exception as e: print(nom, e)
    time.sleep(1)
(OUT / "liste.json").write_text(json.dumps(liste, ensure_ascii=False, indent=1))
print(len(liste), "photos")
