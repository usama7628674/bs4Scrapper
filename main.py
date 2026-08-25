import requests
from bs4 import BeautifulSoup
from fake_useragent import UserAgent

ua = UserAgent()
headers = {'User-Agent': ua.random}

url = "https://www.czone.com.pk/graphic-cards-nvidia-geforce-pakistan-pt.155.aspx"
response = requests.get(url, headers=headers)
soup = BeautifulSoup(response.text, 'html.parser')
nvidia_gpus = soup.find_all('div', class_="media-wrapper")
print(nvidia_gpus)
#for gpu in nvidia_gpus:
#    print(gpu.img['alt'])
