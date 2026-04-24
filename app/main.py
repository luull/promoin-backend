from app.models import OptionValue
from app.models import ProductOption
from collections import defaultdict
from fastapi import HTTPException
from fastapi import FastAPI,Query
import requests
import data.outlet_fore as outletfore
from sqlalchemy.orm import Session
from fastapi import Depends
from app.db import SessionLocal
from app.models import Product
from sqlalchemy import or_
from bs4 import BeautifulSoup
import re

app = FastAPI()
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
URL = "https://kopikenangan.com/outlets"
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
def split_outlets(text):
    return re.split(r'(?<=[a-z\)])(?=[A-Z])', text)

def extract_city(address):
    if not address:
        return "Unknown"

    parts = [p.strip() for p in address.split(",")]

    # 🔥 buang yang kecamatan
    parts = [p for p in parts if not p.lower().startswith("kec")]

    # 🔥 cari kabupaten/kota dulu (prioritas)
    for p in parts:
        if "Kabupaten" in p:
            return p.replace("Kabupaten", "").strip()
        if "Kota" in p:
            return p.replace("Kota", "").strip()

    # 🔥 fallback: ambil sebelum provinsi
    for i, p in enumerate(parts):
        if "Jawa" in p or "Jakarta" in p or "Banten" in p or "Kalimantan" in p:
            if i > 0:
                return parts[i - 1]

    return parts[-1] if parts else "Unknown"

# 🔥 normalisasi nama kota
def clean_city(city):
    mapping = {
        "South Jakarta City": "Jakarta Selatan",
        "West Jakarta City": "Jakarta Barat",
        "Central Jakarta City": "Jakarta Pusat",
        "East Jakarta City": "Jakarta Timur",
        "North Jakarta City": "Jakarta Utara",
    }

    return mapping.get(city, city)


# 🔥 transform ke format kopken
def transform_fore_outlets(data):
    grouped = defaultdict(list)

    for item in data:
        name = item.get("st_name")
        address = item.get("st_address")

        city = extract_city(address)
        city = clean_city(city)

        if name and city:
            grouped[city].append(name)

    result = []

    for city, outlets in grouped.items():
        result.append({
            "city": city,
            "total_outlet": len(outlets),
            "outlets": list(dict.fromkeys(outlets))
        })

    # 🔥 optional: sort kota
    result = sorted(result, key=lambda x: x["city"])

    return result


# 🔥 CONST FINAL (siap API)
FORE_OUTLETS = transform_fore_outlets(outletfore.raw_fore_outlets)
def get_fore_outlets():
    return {
        "brand": "fore",
        "total_city": len(FORE_OUTLETS),
        "data": FORE_OUTLETS
    }
@app.get("/outlets/{brand}")
def get_outlets(brand: str):

    brand = brand.lower()

    brand_map = {
        "fore": get_fore_outlets,
        "kopken": get_outlets_kopken,
        # nanti bisa tambah:
        # "tomoro": get_tomoro_outlets,
    }

    if brand not in brand_map:
        raise HTTPException(status_code=404, detail="Brand not found")

    return brand_map[brand]()
def get_outlets_kopken():
    res = requests.get(URL)
    soup = BeautifulSoup(res.text, "html.parser")

    results = []

    dropdowns = soup.select("div.dropdown")

    for drop in dropdowns:
        city_tag = drop.find("h4")
        answer = drop.find("div", class_="answer")

        if not city_tag or not answer:
            continue

        city_name = city_tag.text.strip()

        columns = answer.select("div.column")

        outlet_list = []

        for col in columns:
            raw_text = col.get_text(separator="\n", strip=True)

            lines = raw_text.split("\n")

            for line in lines:
                splitted = split_outlets(line)

                for name in splitted:
                    name = name.strip()

                    # cleaning
                    name = name.replace("(Container)", "")
                    name = name.replace("  ", " ")

                    if name:
                        outlet_list.append(name)

        # 🔥 remove duplicate + keep order
        outlet_list = list(dict.fromkeys(outlet_list))

        results.append({
            "city": city_name,
            "total_outlet": len(outlet_list),
            "outlets": outlet_list
        })

    return {
        "total_city": len(results),
        "data": results
    }

def format_products(data):
    result = []

    for item in data:
        result.append({
            "id": item.get("id"),
            "name": item.get("name"),
            "desc": item.get("description"),
            "image": item.get("image_url"),
            "category": item.get("category"),
            "price": {
                "original": item.get("original_price"),
                "selling": item.get("selling_price"),
            },
            "is_active": item.get("is_active"),
            "has_options": item.get("has_options"),
            "fields_format": item.get("fields_format"),
        })

    return result


@app.get("/products")
def get_products(
    brand: str = Query(...),
    db: Session = Depends(get_db)
):

    products = db.query(Product).filter(Product.brand == brand).all()

    return {
        "brand": brand,
        "total": len(products),
        "data": [
            {
                "id": p.id,
                "product_id": p.product_id,
                "brand": p.brand,
                "name": p.name,
                "desc": p.description,
                "image": p.image_url,
                "category": p.category,
                "price": {
                    "original": p.original_price,
                    "selling": p.selling_price
                },
                "is_active": p.is_active,
                "has_options": p.has_options,
                "fields_format": p.fields_format,
            }
            for p in products
        ]
    }

@app.get("/products/search")
def search_products(
    q: str,
    brand: str = None,
    db: Session = Depends(get_db)
):
    query = db.query(Product)

    if brand:
        query = query.filter(Product.brand == brand)

    results = query.filter(
        or_(
            Product.name.ilike(f"%{q}%"),
            Product.description.ilike(f"%{q}%")
        )
    ).all()

    return {
        "query": q,
        "total": len(results),
        "data": [
            {
                "id": p.id,
                "product_id": p.product_id,
                "brand": p.brand,
                "name": p.name,
                "desc": p.description,
                "image": p.image_url,
                "price": {
                    "original": p.original_price,
                    "selling": p.selling_price
                },
                "is_active": p.is_active,
                "has_options": p.has_options,
                "fields_format": p.fields_format,
            }
            for p in results
        ]
    }

@app.get("/products/{product_id}/options")
def get_product_options(product_id: str, db: Session = Depends(get_db)):

    rows = db.query(ProductOption, OptionValue)\
        .join(OptionValue, ProductOption.id == OptionValue.option_id)\
        .filter(ProductOption.product_id == product_id)\
        .order_by(ProductOption.display_order, OptionValue.display_order)\
        .all()

    result = {}

    for opt, val in rows:
        if opt.id not in result:
            result[opt.id] = {
                "option_id": opt.id,
                "name": opt.name,
                "type": opt.input_type,
                "is_required": opt.is_required,
                "max_selections": opt.max_selections,
                "display_order": opt.display_order,
                "values": []
            }

        result[opt.id]["values"].append({
            "value": val.value,
            "price": val.price_modifier,
            "display_order": val.display_order
        })

    return list(result.values())