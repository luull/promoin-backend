# seed.py

import uuid
from app.db import SessionLocal
from app.models import Product
import data.tomoro as tomoro

db = SessionLocal()

try:
    
    for item in tomoro.raw_products:
        existing = db.query(Product)\
    .filter_by(product_id=item["id"])\
    .first()

        if existing:
            print(f"⏭️ Skip: {item['name']}")
            continue
        db.add(Product(
            product_id=item["id"],  # 🔥 UUID masuk sini

            brand="tomoro",
            name=item.get("name"),
            description=item.get("description"),
            image_url=item.get("image_url"),
            category=item.get("category"),

            original_price=item.get("original_price"),
            selling_price=item.get("selling_price"),

            is_active=item.get("is_active"),
            has_options=item.get("has_options"),
            fields_format=item.get("fields_format"),
            display_order=item.get("display_order")
        ))

    db.commit()
    print("✅ Data inserted!")

except Exception as e:
    db.rollback()
    print("❌ Error:", e)

finally:
    db.close()