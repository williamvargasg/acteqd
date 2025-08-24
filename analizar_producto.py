import requests
from bs4 import BeautifulSoup
import time

def analizar_producto(url):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    try:
        response = requests.get(url, headers=headers)
        time.sleep(2)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        print(f"=== ANALIZANDO: {url} ===")
        print(f"Status Code: {response.status_code}")
        
        # Buscar elementos con clases relacionadas a precios
        print("\n=== ELEMENTOS CON CLASES DE PRECIO ===")
        price_elements = soup.find_all(['span', 'div'], class_=lambda x: x and ('price' in str(x).lower() or 'precio' in str(x).lower()))
        print(f"Elementos encontrados: {len(price_elements)}")
        for i, elem in enumerate(price_elements):
            print(f"{i+1}. Tag: {elem.name}, Class: {elem.get('class')}, Text: '{elem.get_text().strip()}'")
        
        # Buscar spans que podrían contener precios
        print("\n=== SPANS CON POSIBLES PRECIOS ===")
        all_spans = soup.find_all('span')
        price_spans = []
        for span in all_spans:
            text = span.get_text().strip()
            if text and ('$' in text or (any(char.isdigit() for char in text) and len(text) < 30)):
                price_spans.append(span)
        
        print(f"Spans con posibles precios: {len(price_spans)}")
        for i, span in enumerate(price_spans[:15]):
            print(f"{i+1}. Class: {span.get('class')}, Text: '{span.get_text().strip()}'")
        
        # Buscar selectores específicos que usa nuestro script
        print("\n=== SELECTORES ESPECÍFICOS DEL SCRIPT ===")
        selectors = [
            '.price .woocommerce-Price-amount',
            '.price ins .woocommerce-Price-amount', 
            '.price del .woocommerce-Price-amount',
            '.woocommerce-Price-amount',
            '.price',
            'span.price',
            '.summary .price'
        ]
        
        for selector in selectors:
            elements = soup.select(selector)
            print(f"Selector '{selector}': {len(elements)} elementos")
            for elem in elements[:3]:
                print(f"  - Text: '{elem.get_text().strip()}'")
        
        return soup
        
    except Exception as e:
        print(f"Error: {e}")
        return None

if __name__ == "__main__":
    # Analizar un producto sin precio
    url_sin_precio = "https://www.nafarrate.com/producto/bateria-recargable-3-5v-color-negra"
    analizar_producto(url_sin_precio)