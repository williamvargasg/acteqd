import sys
sys.path.append('d:/scraping')
from extraer_categoria import CategoriaScraper
import time

# URLs de productos que tenían precios N/A
productos_test = [
    "https://www.nafarrate.com/producto/bascula-digital-de-columna-seca-769",
    "https://www.nafarrate.com/producto/bascula-digital-de-columna-BM-769", 
    "https://www.nafarrate.com/producto/bascula-digital-de-columna-seca-777"
]

scraper = CategoriaScraper()

print("=== PROBANDO CORRECCIONES DE PRECIOS ===")
print()

for i, url in enumerate(productos_test, 1):
    print(f"--- PRODUCTO {i} ---")
    print(f"URL: {url}")
    
    try:
        # Usar el método extraer_datos_producto que ya existe
        datos = scraper.extraer_datos_producto(url)
        if datos:
            print(f"Título: {datos.get('titulo', 'N/A')}")
            print(f"Precio Normal: {datos.get('precio', 'N/A')}")
            print(f"Precio Anterior: {datos.get('precio_anterior', 'N/A')}")
            print(f"Descuento: {datos.get('descuento_porcentaje', 'N/A')}")
            print(f"Marca: {datos.get('marca', 'N/A')}")
            print(f"MPN: {datos.get('mpn', 'N/A')}")
            print(f"Código: {datos.get('codigo', 'N/A')}")
            print(f"Disponibilidad: {datos.get('disponibilidad', 'N/A')}")
        else:
            print("Error: No se pudieron extraer los datos del producto")
            
    except Exception as e:
        print(f"Error al procesar el producto: {e}")
    
    print()
    time.sleep(2)  # Pausa entre requests

print("=== PRUEBA COMPLETADA ===")