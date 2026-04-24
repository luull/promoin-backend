import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app.db import SessionLocal
from app.models import ProductOption
import data.option as options

db = SessionLocal()

for opt in options.raw_options:
    db.add(ProductOption(
        id=opt["id"],
        product_id=opt["product_id"],

        name=opt.get("name"),
        input_type=opt.get("input_type"),
        is_required=opt.get("is_required"),
        display_order=opt.get("display_order"),
        max_selections=opt.get("max_selections"),
        template_id=opt.get("template_id"),

        created_at=opt.get("created_at"),
    ))

db.commit()
db.close()

print("Options inserted!")