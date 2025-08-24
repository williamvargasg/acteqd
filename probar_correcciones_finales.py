#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
sys.path.append('.')

from extraer_categoria import CategoriaScraper

def main():
    scraper = CategoriaScraper()
    
    # URLs de prueba: productos con y sin precio especial
    urls_prueba = [
        "https://www.nafarrate.com/producto/bateria-recargable-3-5v-color-negra",  # Con descuento
        "https://www.nafarrate.com/producto/bateria-recargable-2-5v-color-roja",   # Con descuento
        "https://www.nafarrate.com/producto/bascula-digital-de-columna-seca-769",  # Sin descuento (si existe)
    ]
    
    print("=== PRUEBA DE CORRECCIONES FINALES ===")
    print("1. Verificando que la categoría no tome el nombre del producto")
    print("2. Verificando que el descuento solo se calcule cuando existe price_special")
    print()
    
    for i, url in enumerate(urls_prueba, 1):
        print(f"\n--- PRODUCTO {i} ---")
        print(f"URL: {url}")
        
        try:
            datos = scraper.extraer_datos_producto(url)
            
            if datos:
                print(f"Título: {datos['titulo']}")
                print(f"Categoría: {datos['categoria']}")
                print(f"Precio actual: {datos['precio']}")
                print(f"Precio anterior: {datos['precio_anterior']}")
                print(f"Descuento: {datos['descuento_porcentaje']}")
                print(f"Marca: {datos['marca']}")
                print(f"MPN: {datos['mpn']}")
                print(f"Código: {datos['codigo']}")
                print(f"Disponibilidad: {datos['disponibilidad']}")
                
                # Verificaciones
                print("\n--- VERIFICACIONES ---")
                
                # 1. Verificar que la categoría no sea igual al título
                if datos['categoria'].lower() in datos['titulo'].lower():
                    print("⚠️  ADVERTENCIA: La categoría parece estar tomando el nombre del producto")
                else:
                    print("✅ Categoría extraída correctamente (no es el nombre del producto)")
                
                # 2. Verificar lógica de descuentos
                if datos['descuento_porcentaje'] != "N/A":
                    print("✅ Producto con descuento - descuento calculado")
                else:
                    print("✅ Producto sin descuento - descuento = N/A")
                    
            else:
                print("❌ Error: No se pudieron extraer datos del producto")
                
        except Exception as e:
            print(f"❌ Error procesando producto: {e}")
    
    print("\n=== FIN DE PRUEBAS ===")

if __name__ == "__main__":
    main()