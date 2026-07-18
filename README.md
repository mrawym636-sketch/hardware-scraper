# ⚡ CYBERBENCH — Hardware Intelligence Scraper

**CYBERBENCH** is a powerful web application that scrapes hardware product listings from multiple global e‑commerce stores simultaneously.  
It combines **Flask**, **Selenium**, and **BeautifulSoup** to deliver real‑time results in a sleek cyber‑themed interface.

![Python Version](https://img.shields.io/badge/python-3.9+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0.3-green.svg)
![Selenium](https://img.shields.io/badge/Selenium-4.23.0-orange.svg)
![License](https://img.shields.io/badge/license-MIT-lightgrey.svg)

---

## ✨ Features

- 🌍 **Multi‑store search** – Amazon, eBay, Newegg, Jumia, Best Buy (easily extendable)
- ⚡ **Parallel scraping** – searches all selected stores simultaneously
- 🎨 **Cyber‑themed UI** – animated gradients, glowing elements, dark theme
- 🏷️ **Country flags** – each store displays its flag
- 📊 **Export results** – CSV, Excel (XLSX), and JSON
- 🐞 **Debug mode** – saves raw HTML when no results are found (helps fix selector issues)
- 🔒 **Headless Chrome** – runs in the background without opening a browser window

---

## 📁 Project Structure

```
cyberbench/
├── app.py                # Main Flask application
├── requirements.txt      # Python dependencies
├── templates/
│   └── index.html        # Frontend (cyber theme)
├── static/
│   ├── style.css         # Styles (optional)
│   └── app.js            # Client‑side logic (optional)
├── debug_pages/          # Created automatically – raw HTML for debugging
└── README.md             # This file

```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- Google Chrome (or Chromium) installed
- `pip` (Python package manager)

### Installation

1. **Clone or download** the project:
   ```bash
   git clone https://github.com/yourusername/cyberbench.git
   cd cyberbench

---

    (Recommended) Create a virtual environment:
    bash

    python -m venv venv
    source venv/bin/activate   # On Windows: venv\Scripts\activate

    Install dependencies:
    bash

    pip install -r requirements.txt

    Run the application:
    bash

    python app.py

    Open your browser and navigate to http://localhost:8000

🧪 Usage

    Select stores – click the store buttons (active ones are highlighted).

    Enter a search term – e.g., RTX 4070, iPhone 15, gaming mouse.

    Choose result limit – 6, 12, 24, or 48 per store.

    Click SEARCH – results appear grouped by store.

    Export – use CSV, Excel, or JSON buttons to download.

⚙️ Configuration
Adding or removing a store

Edit the SITE_CONFIGS dictionary in app.py. Each entry requires:
python

"store_key": {
    "label": "Display Name",
    "flag": "🇺🇸",               # Emoji flag
    "base_url": "https://...",
    "search_url": "https://.../search?q={query}",
    "wait_selector": ".css-selector",   # Element to wait for after page load
    "card_selector": ".product-card",   # Container of each result
    "title_selector": ".title",
    "price_selector": ".price",
    "link_selector": "a",
    "image_selector": "img",
}

Changing the port

In app.py, modify the last line:
python

app.run(debug=True, host="0.0.0.0", port=8000)   # change 8000 to your preferred port

🐛 Troubleshooting
No products found

    Check the debug_pages/ folder – it saves the raw HTML of the page when no cards are matched.

    Open the saved .html file in your browser to see if it's a CAPTCHA or bot‑check page.

    If it's a bot‑check page, try using a different store (e.g., eBay is often more permissive).

    Update the CSS selectors if the website changed its layout.

CAPTCHA / blocking

Amazon and other large sites frequently block automated requests. To mitigate:

    Try using eBay or Newegg which are more stable.

    Increase the time.sleep() delay in the scrape() function.

    Use a proxy or rotate user‑agents (already set in build_driver()).

Selenium errors

Make sure Google Chrome is installed and up‑to‑date. webdriver-manager handles the driver automatically.
📦 Export Formats
Format	Description
CSV	Comma‑separated values, readable in Excel, Google Sheets
Excel	.xlsx file with formatted columns
JSON	Raw JSON array, useful for developers
🛠️ Built With

    Flask – lightweight web framework

    Selenium – browser automation

    BeautifulSoup – HTML parsing

    webdriver-manager – automatic ChromeDriver management

    openpyxl – Excel export

📝 License

This project is open‑source and available under the MIT License.
🙌 Acknowledgements

    Inspired by the need for a fast, cross‑store hardware price comparison tool.

    Design influenced by cyberpunk aesthetics.

Happy scraping! ⚡🔍
text


---

## 🚀 **Lancement du projet**

```bash
# 1. Installer les dépendances
pip install -r requirements.txt

# 2. Lancer l'application
python app.py

# 3. Ouvrir dans le navigateur
http://localhost:8000
