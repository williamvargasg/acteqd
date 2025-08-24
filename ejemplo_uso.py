#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ejemplo de Uso del Sistema de Scraping Nafarrate.com
Demuestra las diferentes funcionalidades del scraper
"""

import os
import sys
import json
from datetime import datetime

# Importar el manager principal
from main import ScrapingManager

def ejemplo_producto_individual():
    """Ejemplo: Extraer datos de un producto específico"""
    print("\n" + "="*60)
    print("EJEMPLO 1: EXTRACCIÓN DE PRODUCTO INDIVIDUAL")
    print("="*60)
    
    manager = ScrapingManager()
    
    # URL de ejemplo (reemplazar con una URL real)
    url_ejemplo = "https://www.nafarrate.com/producto/tensiometro-digital-omron-m3/"
    
    print(f"Extrayendo datos de: {url_ejemplo}")
    
    try:
        resultado = manager.scrape_single_product(url_ejemplo)
        
        if resultado:
            print("\n✅ DATOS EXTRAÍDOS EXITOSAMENTE:")
            print("-" * 40)
            for campo, valor in resultado.items():
                print(f"{campo.upper():<20}: {valor}")
            
            print("\n📁 Archivos generados en la carpeta 'resultados/'")
        else:
            print("❌ No se pudieron extraer datos del producto")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def ejemplo_categoria():
    """Ejemplo: Extraer productos de una categoría"""
    print("\n" + "="*60)
    print("EJEMPLO 2: EXTRACCIÓN POR CATEGORÍA")
    print("="*60)
    
    manager = ScrapingManager()
    
    # URL de categoría de ejemplo
    categoria_url = "https://www.nafarrate.com/categoria/diagnostico-fisico/"
    max_productos = 10  # Limitar para el ejemplo
    
    print(f"Extrayendo hasta {max_productos} productos de: {categoria_url}")
    
    try:
        resultados = manager.scrape_category(categoria_url, max_productos)
        
        if resultados:
            print(f"\n✅ EXTRACCIÓN COMPLETADA: {len(resultados)} productos")
            print("-" * 50)
            
            # Mostrar resumen de los primeros 3 productos
            for i, producto in enumerate(resultados[:3], 1):
                print(f"\n{i}. {producto.get('titulo', 'Sin título')}")
                print(f"   Precio: {producto.get('precio', 'N/A')}")
                print(f"   Marca: {producto.get('marca', 'N/A')}")
                print(f"   Código: {producto.get('codigo', 'N/A')}")
            
            if len(resultados) > 3:
                print(f"\n... y {len(resultados) - 3} productos más")
            
            print("\n📁 Archivos generados en la carpeta 'resultados/'")
        else:
            print("❌ No se encontraron productos en la categoría")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def ejemplo_marca():
    """Ejemplo: Extraer productos de una marca específica"""
    print("\n" + "="*60)
    print("EJEMPLO 3: EXTRACCIÓN POR MARCA")
    print("="*60)
    
    manager = ScrapingManager()
    
    marca = "welch-allyn"
    max_productos = 15
    
    print(f"Extrayendo hasta {max_productos} productos de la marca: {marca.upper()}")
    
    try:
        resultados = manager.scrape_brand(marca, max_productos)
        
        if resultados:
            print(f"\n✅ EXTRACCIÓN COMPLETADA: {len(resultados)} productos")
            print("-" * 50)
            
            # Análisis de precios
            productos_con_precio = [p for p in resultados if p.get('precio') != 'N/A']
            
            if productos_con_precio:
                precios = []
                for p in productos_con_precio:
                    try:
                        precio_str = p.get('precio', '0').replace(',', '.')
                        precio_num = float(precio_str)
                        precios.append(precio_num)
                    except:
                        continue
                
                if precios:
                    print(f"\n📊 ANÁLISIS DE PRECIOS:")
                    print(f"   Productos con precio: {len(productos_con_precio)}")
                    print(f"   Precio mínimo: €{min(precios):.2f}")
                    print(f"   Precio máximo: €{max(precios):.2f}")
                    print(f"   Precio promedio: €{sum(precios)/len(precios):.2f}")
            
            print("\n📁 Archivos generados en la carpeta 'resultados/'")
        else:
            print("❌ No se encontraron productos de la marca")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def ejemplo_configuracion():
    """Ejemplo: Mostrar y modificar configuración"""
    print("\n" + "="*60)
    print("EJEMPLO 4: GESTIÓN DE CONFIGURACIÓN")
    print("="*60)
    
    manager = ScrapingManager()
    
    print("📋 CONFIGURACIÓN ACTUAL:")
    print("-" * 30)
    
    config_importante = {
        'max_workers': manager.config.get('max_workers'),
        'delay_between_requests': manager.config.get('delay_between_requests'),
        'max_retries': manager.config.get('max_retries'),
        'timeout': manager.config.get('timeout'),
        'use_selenium': manager.config.get('use_selenium'),
        'max_products_per_category': manager.config.get('max_products_per_category'),
        'output_formats': manager.config.get('output_formats')
    }
    
    for key, value in config_importante.items():
        print(f"{key:<25}: {value}")
    
    print("\n💡 RECOMENDACIONES:")
    print("-" * 20)
    print("• max_workers: 2-5 (más hilos = más rápido, pero más carga en el servidor)")
    print("• delay_between_requests: 0.5-2.0 segundos (respeta al servidor)")
    print("• use_selenium: true si hay problemas con JavaScript")
    print("• timeout: 10-30 segundos según tu conexión")
    
    print("\n📝 Para modificar: Edita el archivo 'config.json'")

def ejemplo_resultados():
    """Ejemplo: Mostrar archivos de resultados existentes"""
    print("\n" + "="*60)
    print("EJEMPLO 5: REVISIÓN DE RESULTADOS")
    print("="*60)
    
    resultados_dir = "resultados"
    
    if not os.path.exists(resultados_dir):
        print("📁 No existe el directorio de resultados aún.")
        print("   Se creará automáticamente al ejecutar extracciones.")
        return
    
    archivos = os.listdir(resultados_dir)
    
    if not archivos:
        print("📁 El directorio de resultados está vacío.")
        print("   Ejecuta algunas extracciones primero.")
        return
    
    # Separar por tipo de archivo
    excel_files = [f for f in archivos if f.endswith('.xlsx')]
    json_files = [f for f in archivos if f.endswith('.json')]
    csv_files = [f for f in archivos if f.endswith('.csv')]
    
    print(f"📊 ARCHIVOS ENCONTRADOS: {len(archivos)} total")
    print("-" * 40)
    
    if excel_files:
        print(f"\n📈 Archivos Excel ({len(excel_files)}):")
        for f in sorted(excel_files)[-5:]:  # Últimos 5
            filepath = os.path.join(resultados_dir, f)
            size = os.path.getsize(filepath) / 1024  # KB
            mtime = datetime.fromtimestamp(os.path.getmtime(filepath))
            print(f"   • {f} ({size:.1f} KB, {mtime.strftime('%Y-%m-%d %H:%M')})")
    
    if json_files:
        print(f"\n📋 Archivos JSON ({len(json_files)}):")
        for f in sorted(json_files)[-3:]:  # Últimos 3
            filepath = os.path.join(resultados_dir, f)
            size = os.path.getsize(filepath) / 1024  # KB
            print(f"   • {f} ({size:.1f} KB)")
    
    if csv_files:
        print(f"\n📄 Archivos CSV ({len(csv_files)}):")
        for f in sorted(csv_files)[-3:]:  # Últimos 3
            print(f"   • {f}")
    
    print("\n💡 Los archivos Excel incluyen múltiples hojas con estadísticas")
    print("💡 Los archivos CSV son ideales para importar a otros sistemas")
    print("💡 Los archivos JSON son perfectos para integración con APIs")

def mostrar_menu():
    """Muestra el menú de ejemplos"""
    print("\n" + "="*60)
    print("    EJEMPLOS DE USO - SCRAPER NAFARRATE.COM")
    print("="*60)
    print("1. Extraer producto individual")
    print("2. Extraer productos por categoría")
    print("3. Extraer productos por marca")
    print("4. Ver configuración actual")
    print("5. Revisar resultados existentes")
    print("6. Ejecutar todos los ejemplos")
    print("0. Salir")
    print("="*60)

def main():
    """Función principal con menú interactivo"""
    print("🚀 SISTEMA DE EJEMPLOS PARA SCRAPING NAFARRATE.COM")
    print("\n⚠️  IMPORTANTE: Estos ejemplos usan URLs reales.")
    print("   Asegúrate de tener conexión a internet y respeta los términos del sitio.")
    
    while True:
        mostrar_menu()
        
        try:
            opcion = input("\nSelecciona una opción (0-6): ").strip()
            
            if opcion == "0":
                print("\n👋 ¡Hasta luego! Usa 'python main.py --interactive' para el scraper completo.")
                break
            
            elif opcion == "1":
                ejemplo_producto_individual()
            
            elif opcion == "2":
                ejemplo_categoria()
            
            elif opcion == "3":
                ejemplo_marca()
            
            elif opcion == "4":
                ejemplo_configuracion()
            
            elif opcion == "5":
                ejemplo_resultados()
            
            elif opcion == "6":
                print("\n🔄 EJECUTANDO TODOS LOS EJEMPLOS...")
                ejemplo_configuracion()
                ejemplo_resultados()
                
                confirmar = input("\n¿Continuar con extracciones reales? (s/N): ").strip().lower()
                if confirmar == 's':
                    ejemplo_producto_individual()
                    ejemplo_categoria()
                    ejemplo_marca()
                else:
                    print("✅ Ejemplos de configuración completados.")
            
            else:
                print("❌ Opción no válida. Intenta de nuevo.")
            
            if opcion != "0":
                input("\n⏸️  Presiona Enter para continuar...")
        
        except KeyboardInterrupt:
            print("\n\n⏹️  Operación cancelada por el usuario.")
            break
        except Exception as e:
            print(f"\n❌ Error inesperado: {e}")
            input("Presiona Enter para continuar...")

if __name__ == "__main__":
    main()