# apps/currency_bcv/utils.py
import requests
from bs4 import BeautifulSoup
from decimal import Decimal
import urllib3

# Desactivar advertencias de certificados SSL inseguros si el portal del BCV falla en responder por verificación estricta
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def extraer_tasa_bcv_oficial():
    """
    Se conecta al portal oficial del BCV, extrae el valor del dólar,
    lo limpia de espacios y comas, y lo retorna como un objeto Decimal.
    """
    url = "https://www.bcv.org.ve/"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }

    tasas = {'USD': None, 'EUR': None}
    
    try:
        # Petición segura con un timeout de 15 segundos para evitar bloqueos del hilo principal
        response = requests.get(url, headers=headers, verify=False, timeout=15)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # 1. Extraer Dólar
            cont_dolar = soup.find(id="dolar")
            if cont_dolar:
                val_txt = cont_dolar.find('strong').text.strip()
                tasas['USD'] = Decimal(val_txt.replace('.', '').replace(',', '.'))
                
            # 2. Extraer Euro
            cont_euro = soup.find(id="euro")
            if cont_euro:
                val_txt = cont_euro.find('strong').text.strip()
                tasas['EUR'] = Decimal(val_txt.replace('.', '').replace(',', '.'))
                
    except Exception as e:
        print(f"Error consultando las tasas del BCV: {e}")
        
    return tasas