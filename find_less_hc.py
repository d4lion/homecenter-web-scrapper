import json
import os
import requests

BASE_URL = "https://www.homecenter.com.co/s/search/v1/soco/category/products"
CATEGORY_ID = "cat740116"
START_PAGE = 1
END_PAGE = 5
OUTPUT_DIR = "scraped_pages"
PRICES_DIR = "lowest_prices"

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(PRICES_DIR, exist_ok=True)

def fetch_page(page_number: int):
    params = {
        "categoryId": CATEGORY_ID,
        "currentpage": page_number,
        "zoneId": 166,
        "priceGroup": 1,
        "sortBy": "_score,desc"
    }
    print(f"Solicitando página {page_number}...")
    response = requests.get(BASE_URL, params=params)
    response.raise_for_status()
    return response.json()

def extract_prices(json_data):
    results = json_data["data"]["results"]
    extracted = []

    for product in results:
        # Saltar productos sin precios
        if not product["prices"]:
            continue

        price_item = product["prices"][0]["priceWithoutFormatting"]

        extracted.append({
            "productId": product["productId"],
            "displayName": product["displayName"],
            "price": price_item,
            "url": f"https://www.homecenter.com.co/homecenter-co/product/{product['skuId']}"
        })

    return extracted


all_page_stats = []  # Resumen total

for page in range(START_PAGE, END_PAGE + 1):
    # 1. Pedir la página
    data = fetch_page(page)

    # 2. Guardar JSON crudo
    raw_path = f"{OUTPUT_DIR}/page_{page}.json"
    with open(raw_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    # 3. Extraer precios
    products = extract_prices(data)
    products.sort(key=lambda x: x["price"])

    if not products:
        print(f"⚠️ Página {page} no tiene productos con precio.")
        continue

    # 4. Top 5 de esa página
    top_5 = products[:5]

    # 5. Menor precio de esa página
    lowest = top_5[0]

    # 6. Guardar resumen
    summary = {
        "page": page,
        "lowest_price": lowest,
        "top_5": top_5
    }

    all_page_stats.append(summary)

    # Guardar JSON específico de esta página
    with open(f"{PRICES_DIR}/page_{page}_lowest.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

# 7. Guardar resumen general
with open("pages_summary.json", "w", encoding="utf-8") as f:
    json.dump(all_page_stats, f, indent=2, ensure_ascii=False)

print("\n✔️ Proceso completado correctamente.")
print("✔️ JSON crudos en carpeta:", OUTPUT_DIR)
print("✔️ Precios analizados en carpeta:", PRICES_DIR)
print("✔️ Resumen total en pages_summary.json")
