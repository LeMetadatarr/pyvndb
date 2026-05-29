"""Resolve VNDB ids from URLs and classify their entity kind."""
import pyvndb

urls = [
    "https://vndb.org/v2002",
    "https://vndb.org/c6498/edit",
    "https://vndb.org/p42",
    "https://example.com/not-vndb",
]

for url in urls:
    vid = pyvndb.id_from_url(url)
    kind = pyvndb.id_kind(vid) if vid else None
    print(f"  {url:<40}  -> {vid}  ({kind})")
