"""Search producers/developers and fetch one by id."""
import pyvndb

pyvndb.set_delay(1.0)

for p in pyvndb.search_producer("Nitroplus", results=5):
    print(f"  {p.id}  {p.name}  ({p.type_label}, {p.lang})")

print()
p = pyvndb.get_producer("p42")
print(p.name, "/", p.original)
print("aliases:", ", ".join(p.aliases))
print(p.description[:200], "...")
