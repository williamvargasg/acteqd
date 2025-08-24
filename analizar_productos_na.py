import requests
from bs4 import BeautifulSoup
import json
import time

# Cargar el archivo JSON para encontrar productos con precios N/A
with open('d:/scraping/resultados/categoria__20250819_165615.json', 'r', encoding='utf-8') as f:
    productos = json.load(f)

# Encontrar productos con precios N/A
productos_na = []
for producto in productos:
    if producto.get('precio') == 'N/A':
        productos_na.append(producto)
        if len(productos_na) >= 3:  # Solo analizar los primeros 3
            break

print(f"Encontrados {len(productos_na)} productos con precio N/A")

# Analizar cada producto
for i, producto in enumerate(productos_na):
    print(f"\n=== PRODUCTO {i+1}: {producto.get('titulo', 'Sin título')} ===")
    print(f"URL: {producto.get('url', 'Sin URL')}")
    
    if producto.get('url'):
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            
            response = requests.get(producto['url'], headers=headers, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Buscar todos los elementos que podrían contener precios
                print("\n--- Elementos con clases de precio ---")
                price_classes = ['.price', '.price-new', '.price-old', '.woocommerce-Price-amount', 
                               '.amount', '.regular-price', '.sale-price', '.current-price']
                
                for price_class in price_classes:
                    elements = soup.select(price_class)
                    if elements:
                        print(f"{price_class}: {len(elements)} elementos encontrados")
                        for j, elem in enumerate(elements[:3]):  # Solo mostrar los primeros 3
                            text = elem.get_text(strip=True)
                            if text:
                                print(f"  [{j+1}] {text}")
                
                # Buscar spans que contengan números (posibles precios)
                print("\n--- Spans con números (posibles precios) ---")
                spans = soup.find_all('span')
                price_spans = []
                for span in spans:
                    text = span.get_text(strip=True)
                    # Buscar patrones de precio
                    if any(char.isdigit() for char in text) and ('$' in text or '€' in text or ',' in text or '.' in text):
                        if len(text) < 50:  # Evitar textos muy largos
                            price_spans.append(text)
                
                # Mostrar solo los primeros 10 spans con posibles precios
                for j, span_text in enumerate(price_spans[:10]):
                    print(f"  [{j+1}] {span_text}")
                
                # Buscar divs con clases que contengan 'price'
                print("\n--- Divs con clases que contengan 'price' ---")
                price_divs = soup.find_all('div', class_=lambda x: x and 'price' in x.lower())
                for j, div in enumerate(price_divs[:5]):
                    classes = ' '.join(div.get('class', []))
                    text = div.get_text(strip=True)
                    if text and len(text) < 100:
                        print(f"  [{j+1}] Clase: {classes} | Texto: {text}")
                
            else:
                print(f"Error al acceder a la URL: {response.status_code}")
                
        except Exception as e:
            print(f"Error al analizar el producto: {e}")
        
        time.sleep(2)  # Pausa entre requests

print("\n=== ANÁLISIS COMPLETADO ===")