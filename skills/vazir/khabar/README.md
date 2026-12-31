# KHABAR v1 — khabrein

RSS 2.0, RSS/RDF aur Atom feeds se headline, link aur published waqt nikalo.
Yeh feed reader hai, search engine nahin; Talash ko import ya duplicate nahin karta.
Sirf Python stdlib: urllib, xml.etree aur local disk cache.

## Istemaal

```sh
python skills/vazir/khabar/vazir_khabar.py https://example.org/feed --cache-dir /tmp/khabar
python skills/vazir/khabar/vazir_khabar.py https://example.org/feed --cache-dir /tmp/khabar --offline
python skills/vazir/khabar/vazir_khabar.py https://example.org/feed --cache-dir /tmp/khabar --refresh --limit 5
python skills/vazir/khabar/vazir_khabar.py --test
python skills/vazir/khabar/selftest.py --test
```

Python API: `Khabar(cache_dir=None, timeout=10).read(url, refresh=False, offline=False, limit=20)`.
`parse_feed(bytes)` seedha mock ya caller ke XML ko parhta hai.
Nateeja: ok, url, headlines (title/link/published), source aur warning.

## Cache ka qanoon

Pehli baar network; valid cache milne par dobara network bilkul nahin.
Restart ke baad bhi cache rehta hai. Taza khabrein sirf --refresh par.
--offline kabhi network nahin karta, refresh saath ho tab bhi nahin.
Refresh/network/XML fail ho to purana valid cache warning ke saath milta hai.
Cache na ho aur network fail ho to ok=false aur exit 1. Khaali valid feed ok=true hai.
Cache har exact URL ke SHA-256 naam wali XML file mein hai; atomic replace hota hai.
Default ~/.cache/vazir/khabar; private feed data ko apne munasib local folder mein rakho.
Hash sirf cache filename ke liye hai. Cache plaintext hai, encryption nahin.

## Hudood aur tests

HTTP(S) URLs, baghair credentials; 10 second timeout aur 2 MiB XML limit.
Sirf bharosemand feed URLs do; service par untrusted URLs expose na karo.
Link/published feed ke apne alfaaz hain, date normalize ya articles fetch nahin hote.
Relative links resolve nahin hote. Koi automatic polling, expiry ya router tabdeeli nahin.
Offline unittest mock RSS/Atom, duplicate removal, empty/malformed/oversize XML,
cache restart, network-free hits, refresh, offline fallback aur validation cover karta hai.
Existing Actions har Python file ko --test ke saath chalata hai; workflow nahin badla.

Duplicate check: existing Vazir directories aur recursive repository paths mein
KHABAR/RSS/Atom/feed naam ka module nahin tha; Talash ka fetch/research interface
alag hai. Sirf is naye folder mein tabdeeli ki gayi.
