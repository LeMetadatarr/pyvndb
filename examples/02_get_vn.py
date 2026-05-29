"""Fetch a single visual novel by id and show its full detail."""
import pyvndb

pyvndb.set_delay(1.0)

vn = pyvndb.get_vn("v2002")
print(vn.title, "/", vn.alttitle or vn.olang)
print("released:", vn.released, "| length:", vn.length_label, f"({vn.length_minutes} min)")
print("rating:", vn.rating, "from", vn.votecount, "votes")
print("developers:", ", ".join(vn.developer_names))
print("platforms:", ", ".join(vn.platforms))
print("top tags:", ", ".join(vn.tag_names[:8]))
print()
print(vn.description[:300], "...")
