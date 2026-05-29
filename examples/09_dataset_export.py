"""Export each of the three dataset configs to JSONL + CSV."""
import pyvndb

pyvndb.set_delay(1.0)

# vn config
vns = list(pyvndb.iter_vns(filters=["search", "=", "Steins;Gate"], max_items=5))
print("vn rows:", pyvndb.export_jsonl(vns, "vn.jsonl", "vn"))
pyvndb.export_csv(vns, "vn.csv", "vn")

# characters config
chars = list(pyvndb.characters_of_vn("v2002", max_items=10))
print("character rows:", pyvndb.export_jsonl(chars, "characters.jsonl", "characters"))

# producers config
prods = list(pyvndb.iter_producers(filters=["search", "=", "Nitro"], max_items=10))
print("producer rows:", pyvndb.export_jsonl(prods, "producers.jsonl", "producers"))
