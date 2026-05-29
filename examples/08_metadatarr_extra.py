"""Convert models into metadatarr ExternalIds.extra dicts (canonical vndb_id)."""
import json

import pyvndb

pyvndb.set_delay(1.0)

vn = pyvndb.get_vn("v2002")
character = pyvndb.get_character("c6498")
producer = pyvndb.get_producer("p42")

print("VN extra:")
print(json.dumps(pyvndb.vn_to_extra(vn), ensure_ascii=False, indent=2))
print("\nCharacter extra:")
print(json.dumps(pyvndb.character_to_extra(character), ensure_ascii=False, indent=2))
print("\nProducer extra:")
print(json.dumps(pyvndb.producer_to_extra(producer), ensure_ascii=False, indent=2))
