# bs4Scrapper
Beautifulsoup4 scrapper that uses playwright to open url, then scrolls to the bottom of page, lazy-loaded/infinite scroll products get added to the DOM. Once the page stops growing, `page.content()` retrieves the complete rendered HTML. BeautifulSoup4 parses that HTML. Products, prices, and URLs are extracted. Everything is written to czone_nvidia_gpus.csv.
