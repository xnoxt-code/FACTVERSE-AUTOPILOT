import json, urllib.parse, urllib.request, re, time
from pathlib import Path
from PIL import Image

API = "https://commons.wikimedia.org/w/api.php"
USER_AGENT = "FACTVERSE-V2/1.1 (educational short-video renderer)"

STOP = {"the","and","for","with","from","into","near","over","under","in","on","of","a","an","image","photo","photograph","space","planet","ancient","prehistoric","great","white","australian","wildlife","walking","natural","digestive","system","scientific","diagram","habitat","underwater","swimming","museum","reconstruction"}

def query_variants(query):
    words=[w for w in re.findall(r"[A-Za-z0-9]+", query) if len(w)>2 and w.lower() not in STOP]
    # Try the scene-specific phrase, then its main subject; avoid excessive API calls.
    variants=[query.strip()]
    if words:
        variants.append(words[0])
    return list(dict.fromkeys(x for x in variants if x))

def candidate_is_relevant(query, title, meta):
    description = meta.get("ImageDescription", {}).get("value", "")
    categories = meta.get("Categories", {}).get("value", "")
    object_name = meta.get("ObjectName", {}).get("value", "")
    title_text = re.sub(r"[^a-z0-9]+", " ", title.lower())
    object_text = re.sub(r"[^a-z0-9]+", " ", object_name.lower())
    if any(term in title_text + " " + object_text for term in ("poem","painting","poster","warning sign","map","diagram","illustration","drawing","statue","sculpture","collage","blanket","crochet","knit","textile")):
        return False
    searchable = re.sub(r"<[^>]+>", " ", " ".join((title, description, categories, object_name))).lower()
    searchable = re.sub(r"[^a-z0-9]+", " ", searchable)
    q = query.lower()
    words = [w for w in re.findall(r"[a-z0-9]+", q) if len(w) > 2 and w not in STOP]
    if not words:
        return False
    subject = words[0]
    aliases = {"forest": ("forest", "woodland", "woods", "tree", "trees")}
    subject_terms = aliases.get(subject, (subject,))
    if not any(term in searchable for term in subject_terms):
        return False
    if subject == "venus":
        if not any(term in searchable for term in ("planet","spacecraft","space","astronomy","nasa","radar","surface","cloud","transit","solar system","orbit","akatsuki","jaxa","pioneer","map","atmosphere")):
            return False
    if subject == "octopus":
        if any(term in searchable for term in ("blanket","crochet","knit","textile","plush","stuffed toy","agave","succulent","plant","flower","anemone","coral")):
            return False
        if not any(term in searchable for term in ("octopus","cephalopod","sucker","suckers","tentacle","tentacles","mantle","octopus eye","octopus arm")):
            return False
    if any(term in q for term in ("underwater","ocean","swimming","reef")):
        if not any(term in searchable for term in ("underwater","ocean","reef","sea","marine","water","swimming","aquarium")):
            return False
    # Reject superficially matching images (warning signs, unrelated people/exhibits)
    # when the scene requires a more specific visual context.
    if "forest" in q:
        if not any(term in searchable for term in ("forest", "woodland", "woods", "tree", "trees")):
            return False
    elif any(term in q for term in ("fossil", "teeth", "tooth")):
        if not any(term in searchable for term in ("fossil", "tooth", "teeth", "paleontolog")):
            return False
    elif any(term in q for term in ("underwater", "ocean", "swimming")):
        if not any(term in searchable for term in ("underwater", "ocean", "reef", "sea", "marine", "water", "swimming")):
            return False
    return True

def fetch_commons_images(queries, outdir):
    """Find distinct, reusable Commons images using full scene queries and fallbacks."""
    outdir.mkdir(parents=True, exist_ok=True)
    results, seen_titles, credits = [], set(), []
    for index, query in enumerate(queries, 1):
        chosen=None
        for search_term in query_variants(query):
            params={"action":"query","generator":"search","gsrsearch":search_term,"gsrnamespace":"6","gsrlimit":"60","prop":"imageinfo","iiprop":"url|extmetadata|mime","iiurlwidth":"1600","format":"json"}
            url=API+"?"+urllib.parse.urlencode(params)
            try:
                payload=None
                for attempt in range(2):
                    try:
                        req=urllib.request.Request(url,headers={"User-Agent":USER_AGENT})
                        with urllib.request.urlopen(req,timeout=8) as response:
                            payload=json.loads(response.read().decode("utf-8"))
                        break
                    except urllib.error.HTTPError as exc:
                        if exc.code != 429 or attempt == 1: raise
                        time.sleep(2*(attempt+1))
                pages=payload.get("query",{}).get("pages",{})
                candidates=[]
                for page in pages.values():
                    info=(page.get("imageinfo") or [{}])[0]
                    meta=info.get("extmetadata",{})
                    title=page.get("title","")
                    license_name=meta.get("LicenseShortName",{}).get("value","") or meta.get("License",{}).get("value","")
                    license_url=meta.get("LicenseUrl",{}).get("value","")
                    plain=re.sub(r"<[^>]+>"," ",license_name).lower().replace("-"," ").replace("_"," ")
                    license_text=(plain+" "+license_url.lower())
                    if any(x in license_text for x in ("noncommercial","non-commercial","by-nc","no derivatives","no-derivatives","by-nd")):
                        continue
                    if not any(x in license_text for x in ("public domain","cc0","cc by","creativecommons.org/licenses/by/")):
                        continue
                    if info.get("mime","").lower() not in ("image/jpeg","image/png","image/webp"):
                        continue
                    if not candidate_is_relevant(query, title, meta):
                        continue
                    thumb=info.get("thumburl") or info.get("url")
                    if thumb and title not in seen_titles:
                        candidates.append((page,info,meta,thumb,license_name or license_url))
                if candidates:
                    # Prefer the largest Commons image candidate; don't reuse a file across scenes.
                    chosen=candidates[0]
                    break
            except Exception as exc:
                print(f"Visual lookup failed for {search_term!r}: {exc}")
            time.sleep(0.15)
        if not chosen:
            print(f"No reusable Commons photo found for scene {index}: {query!r}; using original illustration.")
            results.append(None)
            continue
        page,info,meta,thumb,license_name=chosen
        try:
            req=urllib.request.Request(thumb,headers={"User-Agent":USER_AGENT})
            with urllib.request.urlopen(req,timeout=15) as response: raw=response.read()
            target=outdir/f"visual_{index:02d}.jpg"
            temp=outdir/f"visual_{index:02d}.download"
            temp.write_bytes(raw)
            with Image.open(temp) as im: im.verify()
            with Image.open(temp) as im: im.convert("RGB").save(target,"JPEG",quality=94,optimize=True)
            temp.unlink(missing_ok=True)
            if target.stat().st_size < 10000:
                target.unlink(missing_ok=True)
                raise RuntimeError("Downloaded image is unexpectedly small.")
            seen_titles.add(page.get("title",""))
            results.append(target)
            credits.append({"file":page.get("title","Unknown file"),"author":meta.get("Artist",{}).get("value","Unknown author"),"license":license_name,"license_url":meta.get("LicenseUrl",{}).get("value",""),"source":info.get("descriptionurl",""),"credit":meta.get("Credit",{}).get("value","")})
        except Exception as exc:
            print(f"Visual download failed for {query!r}: {exc}")
            results.append(None)
        time.sleep(0.5)
    (outdir/"ATTRIBUTION.json").write_text(json.dumps(credits,ensure_ascii=False,indent=2),encoding="utf-8")
    return results
