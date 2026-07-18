from flask import Flask, render_template, request, jsonify, send_file, Response
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import urllib.parse
from urllib.parse import urljoin
import time
import io
import csv
import json
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from openpyxl import Workbook
from openpyxl.utils import get_column_letter
import os

app = Flask(__name__)

# ============================================
# SITE_CONFIGS مع أعلام الدول
# ============================================
SITE_CONFIGS = {
    "amazon": {
        "label": "Amazon",
        "flag": "🇺🇸",
        "base_url": "https://www.amazon.com",
        "search_url": "https://www.amazon.com/s?k={query}",
        "wait_selector": "[data-component-type='s-search-result']",
        "card_selector": "[data-component-type='s-search-result']",
        "title_selector": "h2 a span, h2 span",
        "price_selector": ".a-price .a-offscreen",
        "link_selector": "h2 a",
        "image_selector": "img.s-image",
    },
    "ebay": {
        "label": "eBay",
        "flag": "🇪🇺",
        "base_url": "https://www.ebay.com",
        "search_url": "https://www.ebay.com/sch/i.html?_nkw={query}",
        "wait_selector": "li.s-item, div.s-item__wrapper",
        "card_selector": "li.s-item, div.s-item__wrapper",
        "title_selector": "div.s-item__title, span[role='heading']",
        "price_selector": "span.s-item__price",
        "link_selector": "a.s-item__link",
        "image_selector": "img.s-item__image-img, img",
    },
    "newegg": {
        "label": "Newegg",
        "flag": "🇺🇸",
        "base_url": "https://www.newegg.com",
        "search_url": "https://www.newegg.com/p/pl?d={query}",
        "wait_selector": "div.item-cell",
        "card_selector": "div.item-cell",
        "title_selector": "a.item-title",
        "price_selector": "li.price-current",
        "link_selector": "a.item-title",
        "image_selector": "a.item-img img",
    },
    "jumia": {
        "label": "Jumia",
        "flag": "🇲🇦",
        "base_url": "https://www.jumia.ma",
        "search_url": "https://www.jumia.ma/catalog/?q={query}",
        "wait_selector": "article.prd",
        "card_selector": "article.prd",
        "title_selector": ".name",
        "price_selector": ".prc",
        "link_selector": "a.core",
        "image_selector": "img.img",
    },
    "alibaba": {
        "label": "Alibaba",
        "flag": "🇨🇳",
        "base_url": "https://www.alibaba.com",
        "search_url": "https://www.alibaba.com/trade/search?SearchText={query}",
        "wait_selector": ".organic-list",
        "card_selector": ".organic-list .offer-item",
        "title_selector": ".title-text",
        "price_selector": ".price",
        "link_selector": "a.title-link",
        "image_selector": "img.img",
    },
    "bestbuy": {
        "label": "Best Buy",
        "flag": "🇺🇸",
        "base_url": "https://www.bestbuy.com",
        "search_url": "https://www.bestbuy.com/site/searchpage.jsp?st={query}",
        "wait_selector": ".sku-item",
        "card_selector": ".sku-item",
        "title_selector": ".sku-title h4 a",
        "price_selector": ".priceView-customer-price span",
        "link_selector": ".sku-title h4 a",
        "image_selector": "img.product-image",
    }
}

def build_driver():
    """تهيئة متصفح Chrome"""
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("window-size=1400,1600")
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    )
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    return driver

DEBUG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "debug_pages")
os.makedirs(DEBUG_DIR, exist_ok=True)

BLOCK_SIGNS = [
    "captcha", "robot check", "are you a human", "unusual traffic",
    "verify you are human", "access denied", "request blocked",
]

def scrape(site_key, query, limit=24):
    """البحث في موقع واحد مع Debug"""
    config = SITE_CONFIGS[site_key]
    url = config["search_url"].format(query=urllib.parse.quote_plus(query))

    driver = build_driver()
    results = []
    debug = {
        "url": url, 
        "page_title": None, 
        "cards_found": 0, 
        "likely_blocked": False, 
        "saved_debug_file": None
    }
    
    try:
        print(f"🔍 Fetching {config['label']} {config['flag']}: {url}")
        driver.get(url)
        
        try:
            WebDriverWait(driver, 12).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, config["wait_selector"]))
            )
        except Exception:
            time.sleep(3)

        page_source = driver.page_source
        debug["page_title"] = driver.title

        soup = BeautifulSoup(page_source, "html.parser")
        cards = soup.select(config["card_selector"])
        debug["cards_found"] = len(cards)

        lowered = page_source.lower()
        debug["likely_blocked"] = any(sign in lowered for sign in BLOCK_SIGNS)

        if not cards:
            filename = f"{site_key}_{int(time.time())}.html"
            filepath = os.path.join(DEBUG_DIR, filename)
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(page_source)
            debug["saved_debug_file"] = filepath
            print(f"[DEBUG] {site_key}: 0 cards matched. Page title: '{debug['page_title']}'. "
                  f"{'Likely blocked!' if debug['likely_blocked'] else ''} "
                  f"HTML saved to {filepath}")

        for card in cards:
            title_el = card.select_one(config["title_selector"])
            price_el = card.select_one(config["price_selector"])
            link_el = card.select_one(config["link_selector"])
            img_el = card.select_one(config["image_selector"])

            title = title_el.get_text(strip=True) if title_el else None
            if not title or title.lower() in ("shop on ebay", ""):
                continue

            price = price_el.get_text(strip=True) if price_el else "N/A"

            link = link_el.get("href") if link_el else None
            if link and config.get("base_url"):
                link = urljoin(config["base_url"], link)

            image = None
            if img_el:
                image = img_el.get("src") or img_el.get("data-src")
            if image and config.get("base_url"):
                image = urljoin(config["base_url"], image)

            results.append({
                "title": title,
                "price": price,
                "link": link,
                "image": image,
                "source": config["label"],
                "flag": config["flag"],
            })

            if len(results) >= limit:
                break
                
        print(f"✅ {config['label']} {config['flag']}: {len(results)} products found")
        
    except Exception as e:
        print(f"❌ Error scraping {site_key}: {e}")
    finally:
        driver.quit()

    return results, debug

@app.route("/")
def index():
    return render_template("index.html", sites=SITE_CONFIGS)

@app.route("/api/search")
def api_search():
    query = request.args.get("q", "").strip()
    sites_param = request.args.get("sites", "amazon,ebay,newegg,jumia,bestbuy")
    limit = request.args.get("limit", 12, type=int)

    sites = [s for s in sites_param.split(",") if s]

    if not query:
        return jsonify({"error": "Query is required."}), 400
    if not sites:
        return jsonify({"error": "At least one site must be selected."}), 400

    unknown = [s for s in sites if s not in SITE_CONFIGS]
    if unknown:
        return jsonify({"error": f"Unknown site(s): {', '.join(unknown)}."}), 400

    print(f"\n🌍 Searching for: {query}")
    print(f"📌 Sites: {sites}")
    print("=" * 50)

    by_site = {}
    debug_by_site = {}
    errors = {}

    with ThreadPoolExecutor(max_workers=min(len(sites), 4)) as executor:
        future_to_site = {
            executor.submit(scrape, site, query, limit): site for site in sites
        }
        for future in as_completed(future_to_site):
            site = future_to_site[future]
            try:
                site_results, site_debug = future.result()
                by_site[site] = site_results
                debug_by_site[site] = site_debug
            except Exception as exc:
                errors[site] = str(exc)
                by_site[site] = []
                debug_by_site[site] = None

    by_site = {site: by_site[site] for site in sites}
    debug_by_site = {site: debug_by_site[site] for site in sites}

    all_results = [item for items in by_site.values() for item in items]
    
    print(f"📊 TOTAL: {len(all_results)} products found")
    print("=" * 50)

    return jsonify({
        "query": query,
        "sites": sites,
        "count": len(all_results),
        "by_site": by_site,
        "results": all_results,
        "errors": errors,
        "debug": debug_by_site,
    })

@app.route("/api/export/csv", methods=["POST"])
def export_csv():
    products = (request.get_json(silent=True) or {}).get("results", [])
    if not products:
        return jsonify({"error": "No results to export."}), 400

    buffer = io.StringIO()
    fieldnames = ["title", "price", "source", "flag", "link", "image"]
    writer = csv.DictWriter(buffer, fieldnames=fieldnames, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(products)

    mem = io.BytesIO(buffer.getvalue().encode("utf-8-sig"))
    filename = f"hardware_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    return send_file(mem, mimetype="text/csv", as_attachment=True, download_name=filename)

@app.route("/api/export/json", methods=["POST"])
def export_json():
    products = (request.get_json(silent=True) or {}).get("results", [])
    if not products:
        return jsonify({"error": "No results to export."}), 400

    payload = json.dumps(products, indent=2, ensure_ascii=False)
    filename = f"hardware_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    return Response(
        payload,
        mimetype="application/json",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )

@app.route("/api/export/excel", methods=["POST"])
def export_excel():
    products = (request.get_json(silent=True) or {}).get("results", [])
    if not products:
        return jsonify({"error": "No results to export."}), 400

    fieldnames = ["title", "price", "source", "flag", "link", "image"]

    wb = Workbook()
    ws = wb.active
    ws.title = "Products"
    ws.append([name.capitalize() for name in fieldnames])

    for product in products:
        ws.append([product.get(field, "") for field in fieldnames])

    for i, field in enumerate(fieldnames, start=1):
        max_len = max([len(field)] + [len(str(p.get(field, ""))) for p in products])
        ws.column_dimensions[get_column_letter(i)].width = min(max_len + 2, 60)

    mem = io.BytesIO()
    wb.save(mem)
    mem.seek(0)

    filename = f"hardware_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    return send_file(
        mem,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        as_attachment=True,
        download_name=filename,
    )

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=8000)