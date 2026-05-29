"""Search visual novels by title and print the top hits."""
import pyvndb

pyvndb.set_delay(1.0)

result = pyvndb.search_vn("Steins;Gate", results=5)
print(f"{len(result)} hits (more={result.more})")
for vn in result:
    print(f"  {vn.id}  {vn.title}  ({vn.year})  rating={vn.rating}  {vn.length_label}")
