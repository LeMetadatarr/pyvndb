"""Search characters and list every character of a visual novel."""
import pyvndb

pyvndb.set_delay(1.0)

c = pyvndb.search_character("Okabe Rintarou", results=1).results[0]
print(c.id, c.name, "/", c.original, "| sex:", c.apparent_sex)
print("traits:", ", ".join(c.trait_names[:10]))
print()

print("Characters of v2002:")
for ch in pyvndb.characters_of_vn("v2002", max_items=10):
    role = ch.vns[0].role if ch.vns else ""
    print(f"  {ch.id}  {ch.name}  [{role}]")
