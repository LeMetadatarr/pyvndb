"""Iterate across pages with iter_vns, following the ``more`` flag."""
import pyvndb

pyvndb.set_delay(1.0)

# All VNs developed by NITRO PLUS (p42), capped at 25.
filters = ["developer", "=", ["id", "=", "p42"]]

count = 0
for v in pyvndb.iter_vns(filters=filters, per_page=25, max_items=25):
    count += 1
    print(f"  {count:>2}. {v.id}  {v.title}  ({v.year})")
print("total yielded:", count)
