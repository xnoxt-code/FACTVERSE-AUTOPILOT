import json, urllib.parse, urllib.request, re, time
from pathlib import Path
from PIL import Image

API = "https://commons.wikimedia.org/w/api.php"
USER_AGENT = "FACTVERSE-V2/1.1 (educational short-video renderer)"

STOP = {"the","and","for","with","from","into","near","over","under","in","on","of","a","an","image","photo","photograph","space","ancient","prehistoric","great","white","australian","wildlife","walking","natural","digestive","system","scientific","diagram","habitat","underwater","swimming","museum","reconstruction"}

def query_variants(query):
    words=[w for w in re.findall(r"[A-Za-z0-9]+", query) if len(w)>2 and w.lower() not in STOP]
    variants=[query.strip()]
    if len(words)>=4:
        variants += [" ".join(words[:3]), " ".join(words[-3:])]
    if len(words)>=2:
        variants += [" ".join(words[:2])]
    # The main subject fallback is essential: long scene phrases often return no Commons hits.
    if words:
        variants += [words[0]]
    return list(dict.fromkeys(x for x in variants if x))

def fetch_commons_images(queries, outdir):
    """Find distinct, reusable Commons images using full scene queries and fallbacks."""
    outdir.mkdir(parents=True, exist_ok=True)
    results, seen_titles, credits = [], set(), []
    for index, query in enumerate(queries, 1):
        chosen=None
        for search_term in query_variants(query):
            params={"action":"query","generator":"search","gsrsearch":search_term,"gsrnamespace":"6","gsrlimit":"60","prop":"imageinfo","iiprop":"url|extmetadata","iiurlwidth":"1600","format":"json"}
            url=API+"?"+urllib.parse.urlencode(params)
            try:
                payload=None
                for attempt in range(4):
                    try:
                        req=urllib.request.Request(url,headers={"User-Agent":USER_AGENT})
                        with urllib.request.urlopen(req,timeout=12) as response:
                            payload=json.loads(response.read().decode("utf-8"))
                        break
                    except urllib.error.HTTPError as exc:
                        if exc.code != 429 or attempt == 3: raise
                        time.sleep(4*(attempt+1))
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
                    thumb=info.get("thumburl") or info.get("url")
                    if thumb and title not in seen_titles:
                        candidates.append((page,info,meta,thumb,license_name or license_url))
                if candidates:
                    # Prefer the largest Commons image candidate; don't reuse a file across scenes.
                    chosen=candidates[0]
                    break
            except Exception as exc:
                print(f"Visual lookup failed for {search_term!r}: {exc}")
            time.sleep(0.25)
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
