import os
import json
import requests
from bs4 import BeautifulSoup
from requests_ntlm import HttpNtlmAuth
from dotenv import load_dotenv
import urllib3

# Suppress insecure cert warning (internal POC only)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Load .env
load_dotenv()

BASE_URL = os.getenv("BASE_URL")    # Used for normalization
API_BASE = os.getenv("API_BASE")    # Used for REST calls
PHASE1_PAGE_URL = os.getenv("PHASE1_PAGE_URL")

SP_USER = os.getenv("SP_USER")
SP_PASS = os.getenv("SP_PASS")
DYN_GUID = os.getenv("DYN_GUID")
DYN_ITEM_ID = os.getenv("DYN_ITEM_ID")

auth = HttpNtlmAuth(SP_USER, SP_PASS)
headers_html = { "Accept": "text/html" }
headers_json = { "Accept": "application/json;odata=verbose" }

os.makedirs("output", exist_ok=True)

# --- Helper to normalize relative URLs ---
def normalize_url(href):
    if not href:
        return None
    return href if href.startswith("http") else f"{BASE_URL}{href}"

# === PHASE 1: Scrape .aspx Page ===
print("📄 Phase 1: Scraping .aspx page...")

try:
    r1 = requests.get(PHASE1_PAGE_URL, auth=auth, headers=headers_html, verify=False)
    r1.raise_for_status()
    soup = BeautifulSoup(r1.text, "lxml")

    page_data = {
        "text": soup.get_text(strip=True),
        "links": [
            {
                "original": a["href"],
                "full": normalize_url(a["href"]),
                "text": a.get_text(strip=True)
            }
            for a in soup.find_all("a", href=True)
        ],
        "images": [
            {"original": img["src"], "full": normalize_url(img["src"])}
            for img in soup.find_all("img", src=True)
        ]
    }

    with open("output/phase1_page_scrape.json", "w") as f:
        json.dump(page_data, f, indent=2)

    print("✅ Phase 1 complete → output/phase1_page_scrape.json")

except Exception as e:
    print(f"❌ Phase 1 error: {e}")

# === PHASE 2: Batch REST API Calls from input/endpoints.json ===
print("\n📡 Phase 2 (Batch): Calling SharePoint API for multiple list items...")

batch_results = []
input_path = "input/endpoints.json"

try:
    with open(input_path, "r") as infile:
        items = json.load(infile)
except Exception as e:
    print(f"❌ Failed to load input endpoints file: {e}")
    items = []

for entry in items:
    guid = entry.get("guid")
    item_id = entry.get("item_id")
    if not guid or not item_id:
        print(f"⚠️ Skipping invalid entry: {entry}")
        continue

    endpoint = f"{API_BASE}/_api/Web/Lists(guid'{guid}')/Items({item_id})/FieldValuesAsText"
    print(f"🔄 Fetching → {endpoint}")

    try:
        r = requests.get(endpoint, auth=auth, headers=headers_json, verify=False)
        r.raise_for_status()
        data = r.json()["d"]

        file_ref = data.get("FileRef")
        owl_url = data.get("OwlLinksUrl")

        batch_results.append({
            "guid": guid,
            "item_id": item_id,
            "normalized": {
                "file_url": normalize_url(file_ref),
                "owl_link": normalize_url(owl_url)
            },
            "original_data": data
        })

    except Exception as e:
        print(f"❌ Error on {guid}:{item_id} → {e}")

# Output to new file
if batch_results:
    with open("output/phase2_batch.json", "w") as f:
        json.dump(batch_results, f, indent=2)
    print("✅ Phase 2 batch output → output/phase2_batch.json")
else:
    print("⚠️ No successful Phase 2 batch results to write.")
