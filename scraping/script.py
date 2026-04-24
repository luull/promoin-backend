import requests
import json

BASE_URL = "https://xuvkrrhhvzcdoqddtkpz.supabase.co/rest/v1"

HEADERS = {
    "apikey": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Inh1dmtycmhodnpjZG9xZGR0a3B6Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3Njk0ODAxNzAsImV4cCI6MjA4NTA1NjE3MH0.Lcg7bt7Z4McPZkXCN2mPY3Ix_NqqRI9LWvXTY2b3WjQ",
    "authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Inh1dmtycmhodnpjZG9xZGR0a3B6Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3Njk0ODAxNzAsImV4cCI6MjA4NTA1NjE3MH0.Lcg7bt7Z4McPZkXCN2mPY3Ix_NqqRI9LWvXTY2b3WjQ",
    "accept": "*/*"
}


# 🔥 1. GET PRODUCTS
def get_products():
    url = f"{BASE_URL}/products"

    params = {
        "select": "*",
        "store_id": "eq.3ddecb84-2443-4712-830d-b4c031d58fae",
        "is_active": "eq.true",
        "order": "display_order.asc"
    }

    res = requests.get(url, headers=HEADERS, params=params)
    return res.json()


# 🔥 2. GET PRODUCT OPTIONS
def get_options(product_id):
    url = f"{BASE_URL}/product_options"

    params = {
        "select": "*",
        "product_id": f"eq.{product_id}",
        "order": "display_order.asc"
    }

    res = requests.get(url, headers=HEADERS, params=params)
    return res.json()


# 🔥 3. GET OPTION VALUES (BATCH 🔥)
def get_values_batch(option_ids):
    if not option_ids:
        return []

    ids = ",".join(option_ids)

    url = f"{BASE_URL}/option_values"

    params = {
        "select": "*",
        "option_id": f"in.({ids})",
        "order": "display_order.asc"
    }

    res = requests.get(url, headers=HEADERS, params=params)
    return res.json()


# 🔥 4. MAIN BUILD FUNCTION
def build_data():
    products = get_products()
    final_data = []

    for p in products:
        print(f"🔄 Processing: {p['name']}")

        product_id = p["id"]

        options = get_options(product_id)

        option_ids = [opt["id"] for opt in options]

        values = get_values_batch(option_ids)

        # 🔥 mapping values ke option_id
        values_map = {}
        for v in values:
            values_map.setdefault(v["option_id"], []).append(v)

        full_options = []

        for opt in options:
            opt_values = values_map.get(opt["id"], [])

            full_options.append({
                "id": opt["id"],
                "name": opt["name"],
                "type": opt["input_type"],
                "is_required": opt["is_required"],
                "max_selections": opt["max_selections"],
                "display_order": opt["display_order"],
                "values": [
                    {
                        "value": v["value"],
                        "price": v["price_modifier"],
                        "display_order": v["display_order"]
                    }
                    for v in opt_values
                ]
            })

        final_data.append({
            "id": p["id"],
            "name": p["name"],
            "description": p["description"],
            "image_url": p["image_url"],
            "price": {
                "original": p["original_price"],
                "selling": p["selling_price"]
            },
            "category": p["category"],
            "options": full_options
        })

    return final_data


# 🚀 RUN
if __name__ == "__main__":
    data = build_data()

    with open("output.json", "w") as f:
        json.dump(data, f, indent=2)

    print("✅ DONE! Saved to output.json")