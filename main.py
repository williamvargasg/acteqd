#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script Principal para Scraping de Productos Nafarrate.com
Interfaz fácil de usar para extraer datos de productos
"""

import os
import sys
import json
import logging
from datetime import datetime
from typing import Dict, List
import argparse

# Importar nuestros scrapers
from product_scraper import ProductScraper
from advanced_scraper import AdvancedProductScraper
from mass_scraper import MassProductScraper

# Configuración de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ScrapingManager:
    def __init__(self):
        self.config = self.load_config()
        self.results_dir = "resultados"
        self.ensure_results_dir()
    
    def load_config(self) -> Dict:
        """Carga configuración desde archivo JSON"""
        config_file = "config.json"
        default_config = {
            "base_url": "https://www.nafarrate.com",
            "max_workers": 3,
            "delay_between_requests": 0.5,
            "max_retries": 3,
            "timeout": 10,
            "use_selenium": False,
            "headless_browser": True,
            "max_products_per_category": 500,
            "max_pages_per_category": 20,
            "save_images": False,
            "output_formats": ["excel", "json"],
            "categories_to_scrape": [
                "diagnostico-fisico",
                "cuidado-en-casa",
                "especialidades"
            ],
            "brands_to_scrape": [
                "welch-allyn",
                "omron",
                "3m",
                "littmann"
            ]
        }
        
        try:
            if os.path.exists(config_file):
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                # Combinar con valores por defecto
                for key, value in default_config.items():
                    if key not in config:
                        config[key] = value
                return config
            else:
                # Crear archivo de configuración por defecto
                with open(config_file, 'w', encoding='utf-8') as f:
                    json.dump(default_config, f, indent=2, ensure_ascii=False)
                logger.info(f"Archivo de configuración creado: {config_file}")
                return default_config
        except Exception as e:
            logger.error(f"Error cargando configuración: {e}")
            return default_config
    
    def ensure_results_dir(self):
        """Crea directorio de resultados si no existe"""
        if not os.path.exists(self.results_dir):
            os.makedirs(self.results_dir)
            logger.info(f"Directorio de resultados creado: {self.results_dir}")
    
    def scrape_single_product(self, url: str) -> Dict:
        """Extrae datos de un producto individual"""
        logger.info(f"Extrayendo datos del producto: {url}")
        
        if self.config["use_selenium"]:
            scraper = AdvancedProductScraper(use_selenium=True)
        else:
            scraper = ProductScraper()
        
        try:
            product_data = scraper.extract_product_data(url)
            
            if product_data:
                # Guardar resultado
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"producto_individual_{timestamp}"
                
                self.save_results([product_data], filename)
                logger.info("Extracción completada exitosamente")
                return product_data
            else:
                logger.error("No se pudieron extraer datos del producto")
                return {}
                
        except Exception as e:
            logger.error(f"Error extrayendo producto: {e}")
            return {}
        finally:
            if hasattr(scraper, 'close'):
                scraper.close()
    
    def scrape_category(self, category_url: str, max_products: int = None) -> List[Dict]:
        """Extrae productos de una categoría específica"""
        logger.info(f"Extrayendo productos de categoría: {category_url}")
        
        if self.config["use_selenium"]:
            scraper = AdvancedProductScraper(use_selenium=True)
        else:
            scraper = AdvancedProductScraper(use_selenium=False)
        
        try:
            max_prods = max_products or self.config["max_products_per_category"]
            products = scraper.scrape_all_products(
                category_url, 
                max_products=max_prods,
                max_pages=self.config["max_pages_per_category"]
            )
            
            if products:
                # Guardar resultados
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                category_name = category_url.split('/')[-2] if category_url.endswith('/') else category_url.split('/')[-1]
                filename = f"categoria_{category_name}_{timestamp}"
                
                self.save_results(products, filename)
                logger.info(f"Extracción de categoría completada: {len(products)} productos")
                return products
            else:
                logger.warning("No se encontraron productos en la categoría")
                return []
                
        except Exception as e:
            logger.error(f"Error extrayendo categoría: {e}")
            return []
        finally:
            if hasattr(scraper, 'close'):
                scraper.close()
    
    def scrape_brand(self, brand_name: str, max_products: int = None) -> List[Dict]:
        """Extrae productos de una marca específica"""
        brand_url = f"{self.config['base_url']}/listado-marcas/marca/{brand_name}/"
        logger.info(f"Extrayendo productos de marca: {brand_name}")
        
        return self.scrape_category(brand_url, max_products)
    
    def scrape_all_categories(self, max_products_per_category: int = None) -> List[Dict]:
        """Extrae productos de todas las categorías configuradas"""
        logger.info("Iniciando extracción masiva de todas las categorías")
        
        scraper = MassProductScraper()
        
        try:
            # Cargar progreso previo si existe
            progress_file = os.path.join(self.results_dir, "progreso_masivo.json")
            if os.path.exists(progress_file):
                scraper.load_progress(progress_file)
                logger.info("Progreso previo cargado")
            
            max_prods = max_products_per_category or self.config["max_products_per_category"]
            
            products = scraper.scrape_all_categories(
                max_workers=self.config["max_workers"],
                max_products_per_category=max_prods
            )
            
            if products:
                # Guardar resultados finales
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"extraccion_masiva_{timestamp}"
                
                self.save_results(products, filename)
                
                # Guardar progreso
                scraper.save_progress(os.path.join(self.results_dir, f"progreso_final_{timestamp}.json"))
                
                logger.info(f"Extracción masiva completada: {len(products)} productos")
                return products
            else:
                logger.warning("No se encontraron productos")
                return []
                
        except Exception as e:
            logger.error(f"Error en extracción masiva: {e}")
            # Guardar progreso en caso de error
            scraper.save_progress(os.path.join(self.results_dir, "progreso_error.json"))
            return scraper.products_data
        finally:
            scraper.session.close()
    
    def save_results(self, products: List[Dict], filename_base: str):
        """Guarda resultados en los formatos especificados"""
        if not products:
            logger.warning("No hay productos para guardar")
            return
        
        import pandas as pd
        
        # Crear DataFrame
        df = pd.DataFrame(products)
        
        # Guardar en Excel si está configurado
        if "excel" in self.config["output_formats"]:
            excel_file = os.path.join(self.results_dir, f"{filename_base}.xlsx")
            
            with pd.ExcelWriter(excel_file, engine='openpyxl') as writer:
                # Hoja principal
                df.to_excel(writer, sheet_name='Productos', index=False)
                
                # Hoja de estadísticas
                stats = {
                    'Total_Productos': len(df),
                    'Con_Precio': len(df[df['precio'] != 'N/A']),
                    'Marcas_Unicas': df['marca'].nunique(),
                    'Categorias_Unicas': df['categoria'].nunique(),
                    'Fecha_Extraccion': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                }
                
                stats_df = pd.DataFrame(list(stats.items()), columns=['Metrica', 'Valor'])
                stats_df.to_excel(writer, sheet_name='Estadisticas', index=False)
                
                # Ajustar ancho de columnas
                for sheet_name in writer.sheets:
                    worksheet = writer.sheets[sheet_name]
                    for column in worksheet.columns:
                        max_length = 0
                        column_letter = column[0].column_letter
                        for cell in column:
                            try:
                                if len(str(cell.value)) > max_length:
                                    max_length = len(str(cell.value))
                            except:
                                pass
                        adjusted_width = min(max_length + 2, 50)
                        worksheet.column_dimensions[column_letter].width = adjusted_width
            
            logger.info(f"Resultados guardados en Excel: {excel_file}")
        
        # Guardar en JSON si está configurado
        if "json" in self.config["output_formats"]:
            json_file = os.path.join(self.results_dir, f"{filename_base}.json")
            with open(json_file, 'w', encoding='utf-8') as f:
                json.dump(products, f, ensure_ascii=False, indent=2)
            logger.info(f"Resultados guardados en JSON: {json_file}")
        
        # Guardar CSV para importación fácil
        csv_file = os.path.join(self.results_dir, f"{filename_base}.csv")
        df.to_csv(csv_file, index=False, encoding='utf-8-sig')
        logger.info(f"Resultados guardados en CSV: {csv_file}")
    
    def show_menu(self):
        """Muestra menú interactivo"""
        print("\n" + "="*60)
        print("    SCRAPER DE PRODUCTOS NAFARRATE.COM")
        print("="*60)
        print("1. Extraer producto individual (URL específica)")
        print("2. Extraer productos de una categoría")
        print("3. Extraer productos de una marca")
        print("4. Extracción masiva (todas las categorías)")
        print("5. Ver configuración actual")
        print("6. Modificar configuración")
        print("7. Ver resultados anteriores")
        print("0. Salir")
        print("="*60)
    
    def run_interactive(self):
        """Ejecuta el scraper en modo interactivo"""
        while True:
            self.show_menu()
            
            try:
                choice = input("\nSelecciona una opción (0-7): ").strip()
                
                if choice == "0":
                    print("¡Hasta luego!")
                    break
                
                elif choice == "1":
                    url = input("Ingresa la URL del producto: ").strip()
                    if url:
                        result = self.scrape_single_product(url)
                        if result:
                            print("\n=== DATOS EXTRAÍDOS ===")
                            for key, value in result.items():
                                print(f"{key.upper()}: {value}")
                
                elif choice == "2":
                    url = input("Ingresa la URL de la categoría: ").strip()
                    max_prods = input("Máximo de productos (Enter para usar configuración): ").strip()
                    max_prods = int(max_prods) if max_prods.isdigit() else None
                    
                    if url:
                        results = self.scrape_category(url, max_prods)
                        print(f"\nExtracción completada: {len(results)} productos")
                
                elif choice == "3":
                    brand = input("Ingresa el nombre de la marca (ej: welch-allyn): ").strip()
                    max_prods = input("Máximo de productos (Enter para usar configuración): ").strip()
                    max_prods = int(max_prods) if max_prods.isdigit() else None
                    
                    if brand:
                        results = self.scrape_brand(brand, max_prods)
                        print(f"\nExtracción completada: {len(results)} productos")
                
                elif choice == "4":
                    confirm = input("¿Confirmas la extracción masiva? Puede tomar mucho tiempo (s/N): ").strip().lower()
                    if confirm == 's':
                        max_prods = input("Máximo por categoría (Enter para usar configuración): ").strip()
                        max_prods = int(max_prods) if max_prods.isdigit() else None
                        
                        results = self.scrape_all_categories(max_prods)
                        print(f"\nExtracción masiva completada: {len(results)} productos")
                
                elif choice == "5":
                    print("\n=== CONFIGURACIÓN ACTUAL ===")
                    for key, value in self.config.items():
                        print(f"{key}: {value}")
                
                elif choice == "6":
                    print("\nModificación de configuración no implementada en modo interactivo.")
                    print("Edita el archivo 'config.json' manualmente.")
                
                elif choice == "7":
                    if os.path.exists(self.results_dir):
                        files = [f for f in os.listdir(self.results_dir) if f.endswith(('.xlsx', '.json', '.csv'))]
                        if files:
                            print("\n=== RESULTADOS ANTERIORES ===")
                            for i, file in enumerate(files[-10:], 1):  # Últimos 10
                                print(f"{i}. {file}")
                        else:
                            print("\nNo hay resultados anteriores.")
                    else:
                        print("\nNo hay directorio de resultados.")
                
                else:
                    print("Opción no válida. Intenta de nuevo.")
                
                input("\nPresiona Enter para continuar...")
                
            except KeyboardInterrupt:
                print("\n\nOperación cancelada por el usuario.")
                break
            except Exception as e:
                print(f"\nError: {e}")
                input("Presiona Enter para continuar...")

def main():
    parser = argparse.ArgumentParser(description='Scraper de productos Nafarrate.com')
    parser.add_argument('--url', help='URL específica de producto a extraer')
    parser.add_argument('--category', help='URL de categoría a extraer')
    parser.add_argument('--brand', help='Nombre de marca a extraer')
    parser.add_argument('--mass', action='store_true', help='Extracción masiva')
    parser.add_argument('--max-products', type=int, help='Máximo número de productos')
    parser.add_argument('--interactive', action='store_true', help='Modo interactivo')
    
    args = parser.parse_args()
    
    manager = ScrapingManager()
    
    try:
        if args.interactive or len(sys.argv) == 1:
            # Modo interactivo
            manager.run_interactive()
        
        elif args.url:
            # Producto individual
            result = manager.scrape_single_product(args.url)
            if result:
                print("\n=== DATOS EXTRAÍDOS ===")
                for key, value in result.items():
                    print(f"{key.upper()}: {value}")
        
        elif args.category:
            # Categoría específica
            results = manager.scrape_category(args.category, args.max_products)
            print(f"\nExtracción completada: {len(results)} productos")
        
        elif args.brand:
            # Marca específica
            results = manager.scrape_brand(args.brand, args.max_products)
            print(f"\nExtracción completada: {len(results)} productos")
        
        elif args.mass:
            # Extracción masiva
            results = manager.scrape_all_categories(args.max_products)
            print(f"\nExtracción masiva completada: {len(results)} productos")
        
        else:
            print("Usa --help para ver las opciones disponibles o --interactive para modo interactivo")
    
    except KeyboardInterrupt:
        print("\nOperación cancelada por el usuario.")
    except Exception as e:
        logger.error(f"Error en main: {e}")

if __name__ == "__main__":
    main()