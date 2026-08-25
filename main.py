# import requests
# from bs4 import BeautifulSoup
# from fake_useragent import UserAgent

# ua = UserAgent()
# headers = {'User-Agent': ua.random}

# url = "https://www.czone.com.pk/graphic-cards-nvidia-geforce-pakistan-pt.155.aspx"
# response = requests.get(url, headers=headers)
# print(response.text)
# soup = BeautifulSoup(response.text, 'html.parser')
# nvidia_gpus = soup.find_all('div', class_="content-wrapper")
# #print(nvidia_gpus)
# #for gpu in nvidia_gpus:
# #    print(gpu.img['alt'])

import csv
import re
import time
from urllib.parse import urljoin

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup


URL = "https://www.czone.com.pk/graphic-cards-nvidia-geforce-pakistan-pt.155.aspx"
OUTPUT = "czone_nvidia_gpus.csv"


def scroll_until_loaded(page, max_scrolls=100, wait_ms=2000):
    """Scroll down repeatedly until no new content is loaded."""

    previous_height = 0
    unchanged_count = 0

    for i in range(max_scrolls):
        # Current page height
        height = page.evaluate("document.body.scrollHeight")

        # Scroll to bottom
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")

        # Give lazy-loaded content time to appear
        page.wait_for_timeout(wait_ms)

        new_height = page.evaluate("document.body.scrollHeight")

        print(
            f"Scroll {i + 1}: "
            f"height={new_height}"
        )

        if new_height == previous_height:
            unchanged_count += 1
        else:
            unchanged_count = 0

        # Require several consecutive unchanged heights
        # because network/lazy-loading can be delayed.
        if unchanged_count >= 3:
            print("No more content appears to be loading.")
            break

        previous_height = new_height


def extract_products(html):
    soup = BeautifulSoup(html, "html.parser")

    products = []

    # Find all links that look like product links.
    # We then inspect their surrounding elements for prices.
    for link in soup.find_all("a", href=True):

        name = link.get_text(" ", strip=True)

        if not name or len(name) < 10:
            continue

        container = link

        # Walk upward through likely product-card containers.
        for _ in range(6):
            container = container.parent

            if container is None:
                break

            text = container.get_text(" ", strip=True)

            # Pakistani price formats:
            # Rs. 123,456
            # Rs 123,456
            # PKR 123,456
            price_match = re.search(
                r"(?:Rs\.?|PKR)\s*[\d,]+(?:\.\d+)?",
                text,
                re.IGNORECASE
            )

            if price_match:
                price = price_match.group(0)

                product_url = urljoin(
                    URL,
                    link["href"]
                )

                products.append({
                    "name": name,
                    "price": price,
                    "url": product_url,
                })

                break

    # Remove duplicates
    unique = {}

    for product in products:
        key = (
            product["name"].lower().strip(),
            product["price"].replace(" ", "")
        )

        unique[key] = product

    return list(unique.values())


with sync_playwright() as p:

    browser = p.chromium.launch(
        headless=True
    )

    page = browser.new_page(
        viewport={
            "width": 1440,
            "height": 900,
        },
        user_agent=(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/139.0.0.0 Safari/537.36"
        )
    )

    print("Opening Czone...")
    page.goto(
        URL,
        wait_until="domcontentloaded",
        timeout=60000
    )

    page.wait_for_timeout(3000)

    print("Scrolling through all products...")
    scroll_until_loaded(page)

    # Get the fully rendered DOM after scrolling.
    html = page.content()

    browser.close()


# Parse rendered HTML with BeautifulSoup4
products = extract_products(html)

print(f"\nFound {len(products)} products\n")

for product in products:
    print(
        f"{product['name']} | "
        f"{product['price']} | "
        f"{product['url']}"
    )


# Save CSV
with open(
    OUTPUT,
    "w",
    newline="",
    encoding="utf-8"
) as f:

    writer = csv.DictWriter(
        f,
        fieldnames=["name", "price", "url"]
    )

    writer.writeheader()
    writer.writerows(products)

print(f"\nSaved to {OUTPUT}")



