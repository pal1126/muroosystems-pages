"""Compare visitor-facing Pages URLs with the browser-tested release."""
from os import environ
from pathlib import Path
from time import sleep
from urllib.error import URLError
from urllib.request import urlopen

base = environ["SITE_URL"].rstrip("/")
assets = ["reading-v2.css", "ispra-campus.webp", "ispra-equipment.webp", "uz-nukem-signing.webp", "site.js", "search-engine.js", "search-excerpts.js", "site-search.js",
          "site-search-en.js", "site-search-ja.json", "site-search-en.json", "source-search-ja.json", "source-search-en.json"]
from concurrent.futures import ThreadPoolExecutor
routes = [p.parent.relative_to("public").as_posix() + "/" for p in sorted(Path("public").glob("*/**/index.html"))]
routes.extend(["", "sitemap.xml", "robots.txt"])
routes.extend("assets/" + name for name in assets)
def verify(route):
    path = Path("public", route)
    expected = (path / "index.html" if path.is_dir() else path).read_bytes()
    for attempt in range(4):
        try:
            with urlopen(f"{base}/{route}", timeout=20) as response:
                if not response.geturl().startswith("https://"):
                    raise SystemExit("HTTPS required")
                if not route:
                    print("HTTPS response, HSTS:", response.headers.get("Strict-Transport-Security"))
                if response.status == 200 and response.read() == expected:
                    print("Verified", route, len(expected), "bytes")
                    break
                problem = "response differs from release"
        except (URLError, TimeoutError) as error:
            problem = str(error)
        if attempt < 3:
            sleep(5)
    else:
        raise SystemExit(f"{route}: {problem}")

with ThreadPoolExecutor(max_workers=4) as pool:
    list(pool.map(verify, routes))
print("Verified all", len(routes), "published routes and assets")
