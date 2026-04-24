import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db import SessionLocal
from app.models import OptionValue
import data.option_value as options

db = SessionLocal()

for val in options.raw_options:
    db.add(OptionValue(
        id=val["id"],
        option_id=val["option_id"],

        value=val.get("value"),
        price_modifier=val.get("price_modifier"),
        display_order=val.get("display_order"),
        created_at=val.get("created_at"),
    ))

db.commit()
db.close()

print("✅ Option values inserted!")