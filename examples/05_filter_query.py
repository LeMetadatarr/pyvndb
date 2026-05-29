"""Run a raw filter query: highly-rated English VNs released since 2015.

VNDB filters are nested lists. Compound filters use ``["and", f1, f2, ...]``.
"""
import pyvndb
from pyvndb import vn

pyvndb.set_delay(1.0)

filters = [
    "and",
    ["lang", "=", "en"],
    ["released", ">=", "2015-01-01"],
    ["rating", ">=", "80"],
]

result = vn.query(filters=filters, results=10, sort="rating", reverse=True)
for v in result:
    print(f"  {v.rating:>5}  {v.id}  {v.title}  ({v.year})")
