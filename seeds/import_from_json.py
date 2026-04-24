import json
import os
import sys
import uuid

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
sys.path.append(BASE_DIR)

from app.db import SessionLocal
from app.models import Product, ProductOption, OptionValue

SCRAPING_DIR = os.path.join(BASE_DIR, "scraping")

db = SessionLocal()

files = [f for f in os.listdir(SCRAPING_DIR) if f.endswith(".json")]

for file in files:
    path = os.path.join(SCRAPING_DIR, file)

    print(f"\n📥 Import {file}")

    with open(path) as f:
        data = json.load(f)

    for p in data:
        print(f"📦 Sync product: {p['name']}")

        existing = db.query(Product)\
            .filter_by(product_id=p["id"])\
            .first()

        # 🔥 PRODUCT UPSERT
        if existing:
            product = existing
            product.name = p["name"]
            product.description = p.get("description")
            product.image_url = p.get("image_url")
            product.category = p.get("category")
            product.original_price = p["price"]["original"]
            product.selling_price = p["price"]["selling"]
            product.has_options = p.get("has_options", False)

            print("🔄 Update product")
        else:
            product = Product(
                product_id=p["id"],
                brand=file.replace(".json", ""),
                name=p["name"],
                description=p.get("description"),
                image_url=p.get("image_url"),
                category=p.get("category"),
                original_price=p["price"]["original"],
                selling_price=p["price"]["selling"],
                is_active=True,
                has_options=p.get("has_options", False),
            )
            db.add(product)
            print("🆕 Insert product")

        # 🔥 DELETE OLD OPTIONS + VALUES
        old_options = db.query(ProductOption)\
            .filter_by(product_id=p["id"])\
            .all()

        for opt in old_options:
            db.query(OptionValue)\
                .filter_by(option_id=opt.id)\
                .delete()

        db.query(ProductOption)\
            .filter_by(product_id=p["id"])\
            .delete()

        db.flush()

        # 🔥 INSERT NEW OPTIONS
        for opt in p.get("options", []):
            option_id = str(uuid.uuid4())

            option = ProductOption(
                id=option_id,
                product_id=p["id"],
                name=opt["name"],
                input_type=opt["type"],
                is_required=opt.get("is_required", False),
                max_selections=opt.get("max_selections", 1),
                display_order=opt.get("display_order", 0),
            )

            db.add(option)
            db.flush() 

            # 🔥 INSERT VALUES
            for v in opt.get("values", []):
                db.add(OptionValue(
                    id=str(uuid.uuid4()),
                    option_id=option_id,
                    value=v["value"],
                    price_modifier=v["price"],
                    display_order=v.get("display_order", 0),
                ))

# 🔥 COMMIT SEKALI
db.commit()
db.close()

print("\n✅ DONE SYNC ALL DATA")