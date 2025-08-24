import sys
sys.path.append('.')
from extraer_categoria import CategoriaScraper

def probar_extraccion_precio():
    scraper = CategoriaScraper()
    
    # Probar con el producto que sabemos que tiene precios
    url_producto = "https://www.nafarrate.com/producto/bateria-recargable-3-5v-color-negra"
    
    print(f"Probando extracción de precios para: {url_producto}")
    print("=" * 60)
    
    # Extraer datos del producto
    datos = scraper.extraer_datos_producto(url_producto)
    
    if datos:
        print(f"Título: {datos['titulo']}")
        print(f"Precio actual: {datos['precio']}")
        print(f"Precio anterior: {datos['precio_anterior']}")
        print(f"Descuento: {datos['descuento_porcentaje']}")
        print(f"Marca: {datos['marca']}")
        print(f"MPN: {datos['mpn']}")
        print(f"Código: {datos['codigo']}")
        print(f"Disponibilidad: {datos['disponibilidad']}")
    else:
        print("No se pudieron extraer los datos del producto")
    
    # Probar con otro producto que tenga precios
    print("\n" + "=" * 60)
    url_producto2 = "https://www.nafarrate.com/producto/bateria-recargable-2-5v-color-roja"
    print(f"Probando con: {url_producto2}")
    
    datos2 = scraper.extraer_datos_producto(url_producto2)
    if datos2:
        print(f"Título: {datos2['titulo']}")
        print(f"Precio actual: {datos2['precio']}")
        print(f"Precio anterior: {datos2['precio_anterior']}")
        print(f"Descuento: {datos2['descuento_porcentaje']}")
        print(f"Marca: {datos2['marca']}")
        print(f"MPN: {datos2['mpn']}")
        print(f"Código: {datos2['codigo']}")
    else:
        print("No se pudieron extraer los datos del producto")

if __name__ == "__main__":
    probar_extraccion_precio()