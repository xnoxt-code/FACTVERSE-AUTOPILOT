import json, urllib.parse, urllib.request, re
from pathlib import Path
from PIL import Image, ImageOps

API = "https://commons.wikimedia.org/w/api.php"
USER_AGENT = "FACTVERSE-V2/1.0 (educational short-video renderer)"

def fetch_commons_images(queries, outdir):
    """Fetch distinct reusable Wikimedia Commons images and preserve attribution."""
    outdir.mkdir(parents=True, exist_ok=True)
    results, seen, credits = [], set(), []
    for index, query in enumerate(queries, 1):
        params = {
            "action":"query", "generator":"search",
            "gsrsearch":query,
            "gsrnamespace":"6", "gsrlimit":"50",
            "prop":"imageinfo", "iiprop":"url|extmetadata",
            "iiurlwidth":"1400", "format":"json"
        }
        url = API + "?" + urllib.parse.urlencode(params)
        try:
            req = urllib.request.Request(url, headers={"User-Agent":USER_AGENT})
            with urllib.request.urlopen(req, timeout=18) as response:
                payload=json.loads(response.read().decode("utf-8"))
            pages=payload.get("query",{}).get("pages",{})
            chosen=None
            for page in pages.values():
                info=(page.get("imageinfo") or [{}])[0]
                meta=info.get("extmetadata",{})
                license_name=meta.get("LicenseShortName",{}).get("value","")
                license_url=meta.get("LicenseUrl",{}).get("value","")
                if not license_name:
                    license_name=meta.get("License",{}).get("value","")
                plain_license=re.sub(r"<[^>]+>"," ",license_name).lower().replace("-", " ").replace("_"," ")
                url_license=license_url.lower()
                allowed=("public domain","cc0","cc by","creativecommons.org/licenses/by/")
                if not any(x in plain_license for x in allowed) and not any(x in url_license for x in allowed):
                    continue
                thumb=info.get("thumburl") or info.get("url")
                if thumb and thumb not in seen:
                    chosen=(page,info,meta,thumb,license_name); break
            if not chosen:
                results.append(None); continue
            page,info,meta,thumb,license_name=chosen
            req=urllib.request.Request(thumb,headers={"User-Agent":USER_AGENT})
            with urllib.request.urlopen(req,timeout=25) as response:
                raw=response.read()
            target=outdir/f"visual_{index:02d}.jpg"
            target.write_bytes(raw)
            # Verify that the downloaded asset is a decodable image.
            with Image.open(target) as im:
                im.verify()
            seen.add(thumb)
            results.append(target)
            title=page.get("title","Unknown file")
            artist=meta.get("Artist",{}).get("value","Unknown author")
            credit=meta.get("Credit",{}).get("value","")
            source=info.get("descriptionurl","")
            terms=meta.get("LicenseUrl",{}).get("value","")
            credits.append({"file":title,"author":artist,"license":license_name,"license_url":terms,"source":source,"credit":credit})
        except Exception as exc:
            print(f"Visual lookup failed for '{query}': {exc}")
            results.append(None)
    (outdir/"ATTRIBUTION.json").write_text(json.dumps(credits,ensure_ascii=False,indent=2),encoding="utf-8")
    return results
