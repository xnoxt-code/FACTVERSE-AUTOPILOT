import json, urllib.parse, urllib.request, re
from pathlib import Path
from PIL import Image, ImageOps

API = "https://commons.wikimedia.org/w/api.php"
USER_AGENT = "FACTVERSE-V2/1.0 (educational short-video renderer)"

def fetch_commons_images(queries, outdir):
    """Fetch distinct reusable Commons photos; retry broader scene-specific terms."""
    outdir.mkdir(parents=True, exist_ok=True)
    results, seen, credits = [], set(), []
    for index, query in enumerate(queries, 1):
        words=[w for w in re.findall(r"[A-Za-z0-9]+", query) if len(w)>2]
        variants=[query, " ".join(words[:3]), " ".join(words[:2]), words[-1] if words else query]
        chosen=None
        for search_term in dict.fromkeys(variants):
            params={"action":"query","generator":"search","gsrsearch":search_term,"gsrnamespace":"6","gsrlimit":"50","prop":"imageinfo","iiprop":"url|extmetadata","iiurlwidth":"1400","format":"json"}
            url=API+"?"+urllib.parse.urlencode(params)
            try:
                req=urllib.request.Request(url,headers={"User-Agent":USER_AGENT})
                with urllib.request.urlopen(req,timeout=20) as response:
                    payload=json.loads(response.read().decode("utf-8"))
                pages=payload.get("query",{}).get("pages",{})
                for page in pages.values():
                    info=(page.get("imageinfo") or [{}])[0]
                    meta=info.get("extmetadata",{})
                    license_name=meta.get("LicenseShortName",{}).get("value","") or meta.get("License",{}).get("value","")
                    license_url=meta.get("LicenseUrl",{}).get("value","")
                    plain=re.sub(r"<[^>]+>"," ",license_name).lower().replace("-"," ").replace("_"," ")
                    url_license=license_url.lower()
                    allowed=("public domain","cc0","cc by","creativecommons.org/licenses/by/")
                    if not any(x in plain for x in allowed) and not any(x in url_license for x in allowed):
                        continue
                    thumb=info.get("thumburl") or info.get("url")
                    if thumb and thumb not in seen:
                        chosen=(page,info,meta,thumb,license_name or license_url)
                        break
                if chosen: break
            except Exception as exc:
                print(f"Visual lookup failed for {search_term!r}: {exc}")
        if not chosen:
            results.append(None)
            continue
        page,info,meta,thumb,license_name=chosen
        try:
            req=urllib.request.Request(thumb,headers={"User-Agent":USER_AGENT})
            with urllib.request.urlopen(req,timeout=25) as response:
                raw=response.read()
            target=outdir/f"visual_{index:02d}.jpg"
            target.write_bytes(raw)
            with Image.open(target) as im: im.verify()
            seen.add(thumb)
            results.append(target)
            credits.append({"file":page.get("title","Unknown file"),"author":meta.get("Artist",{}).get("value","Unknown author"),"license":license_name,"license_url":meta.get("LicenseUrl",{}).get("value",""),"source":info.get("descriptionurl",""),"credit":meta.get("Credit",{}).get("value","")})
        except Exception as exc:
            print(f"Visual download failed for {query!r}: {exc}")
            results.append(None)
    (outdir/"ATTRIBUTION.json").write_text(json.dumps(credits,ensure_ascii=False,indent=2),encoding="utf-8")
    return results
