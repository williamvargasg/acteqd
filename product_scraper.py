#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Scraper de productos para Nafarrate.com
Extrae datos de productos incluyendo precios, nombres, códigos, marcas y disponibilidad
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import re
import time
import logging
from urllib.parse import urljoin, urlparse
from typing import Dict, List, Optional

# Configuración de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class ProductScraper:
    def __init__(self, base_url: str = "https://www.nafarrate.com"):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.products_data = []
    
    def extract_product_data(self, product_url: str) -> Optional[Dict]:
        """
        Extrae datos de un producto específico desde su URL
        """
        try:
            response = self.session.get(product_url)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extraer título del producto
            title_element = soup.find('h1', class_='product-title')
            title = title_element.get_text(strip=True) if title_element else "N/A"
            
            # Extraer precio
            price_element = soup.find('span', id='price-old')
            if not price_element:
                price_element = soup.find('span', class_='price-new')
            price = price_element.get_text(strip=True) if price_element else "N/A"
            
            # Limpiar precio (remover caracteres no numéricos excepto punto y coma)
            price_clean = re.sub(r'[^\d.,]', '', price) if price != "N/A" else "N/A"
            
            # Extraer datos de la descripción
            description_div = soup.find('div', class_='description')
            marca = "N/A"
            mpn = "N/A"
            codigo = "N/A"
            disponibilidad = "N/A"
            
            if description_div:
                # Extraer marca
                marca_link = description_div.find('a', href=re.compile(r'/listado-marcas/marca/'))
                if marca_link:
                    marca = marca_link.get_text(strip=True)
                
                # Extraer MPN
                mpn_match = re.search(r'MPN:</span>\s*([^<]+)', str(description_div))
                if mpn_match:
                    mpn = mpn_match.group(1).strip()
                
                # Extraer Código
                codigo_match = re.search(r'Código:</span>\s*([^<]+)', str(description_div))
                if codigo_match:
                    codigo = codigo_match.group(1).strip()
                
                # Extraer Disponibilidad
                disp_match = re.search(r'Disponibilidad:</span>\s*([^<]+)', str(description_div))
                if disp_match:
                    disponibilidad = disp_match.group(1).strip()
            
            # Extraer categoría desde breadcrumbs o navegación
            categoria = "N/A"
            breadcrumb = soup.find('div', class_='breadcrumb') or soup.find('nav', class_='breadcrumb')
            if breadcrumb:
                links = breadcrumb.find_all('a')
                if len(links) > 1:
                    categoria = links[-2].get_text(strip=True)  # Penúltimo elemento
            
            product_data = {
                'titulo': title,
                'precio': price_clean,
                'marca': marca,
                'mpn': mpn,
                'codigo': codigo,
                'disponibilidad': disponibilidad,
                'categoria': categoria,
                'url': product_url
            }
            
            logger.info(f"Datos extraídos para: {title}")
            return product_data
            
        except requests.RequestException as e:
            logger.error(f"Error al acceder a {product_url}: {e}")
            return None
        except Exception as e:
            logger.error(f"Error al procesar {product_url}: {e}")
            return None
    
    def get_product_links(self, category_url: str, max_pages: int = None) -> List[str]:
        """
        Obtiene todos los enlaces de productos desde una página de categoría
        """
        product_links = []
        page = 1
        
        while True:
            if max_pages and page > max_pages:
                break
                
            # Construir URL de página
            page_url = f"{category_url}?page={page}" if page > 1 else category_url
            
            try:
                response = self.session.get(page_url)
                response.raise_for_status()
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Buscar enlaces de productos
                product_elements = soup.find_all('a', href=re.compile(r'/producto/'))
                
                if not product_elements:
                    logger.info(f"No se encontraron más productos en la página {page}")
                    break
                
                for element in product_elements:
                    href = element.get('href')
                    if href:
                        full_url = urljoin(self.base_url, href)
                        if full_url not in product_links:
                            product_links.append(full_url)
                
                logger.info(f"Página {page}: {len(product_elements)} productos encontrados")
                page += 1
                time.sleep(1)  # Pausa entre páginas
                
            except requests.RequestException as e:
                logger.error(f"Error al acceder a la página {page}: {e}")
                break
        
        logger.info(f"Total de productos encontrados: {len(product_links)}")
        return product_links
    
    def scrape_products(self, start_url: str, max_products: int = None) -> List[Dict]:
        """
        Scraping principal de productos
        """
        logger.info(f"Iniciando scraping desde: {start_url}")
        
        # Obtener enlaces de productos
        product_links = self.get_product_links(start_url)
        
        if max_products:
            product_links = product_links[:max_products]
        
        # Extraer datos de cada producto
        for i, product_url in enumerate(product_links, 1):
            logger.info(f"Procesando producto {i}/{len(product_links)}: {product_url}")
            
            product_data = self.extract_product_data(product_url)
            if product_data:
                self.products_data.append(product_data)
            
            # Pausa entre requests
            time.sleep(0.5)
        
        return self.products_data
    
    def save_to_excel(self, filename: str = "productos_extraidos.xlsx"):
        """
        Guarda los datos extraídos en un archivo Excel
        """
        if not self.products_data:
            logger.warning("No hay datos para guardar")
            return
        
        df = pd.DataFrame(self.products_data)
        df.to_excel(filename, index=False)
        logger.info(f"Datos guardados en {filename}")
        logger.info(f"Total de productos extraídos: {len(self.products_data)}")

# Función principal para testing
def main():
    # URL de ejemplo - ajustar según necesidades
    scraper = ProductScraper()
    
    # Ejemplo de uso con una URL específica de producto
    test_url = "https://www.nafarrate.com/producto/estuche-diagnostico-recargable-welch-allyn-led-97200-cl"
    
    logger.info("Iniciando test de extracción de producto individual")
    product_data = scraper.extract_product_data(test_url)
    
    if product_data:
        print("\nDatos extraídos:")
        for key, value in product_data.items():
            print(f"{key}: {value}")
    
    # Para scraping masivo, descomentar las siguientes líneas:
    # category_url = "https://www.nafarrate.com/listado-marcas/marca/welch-allyn/"
    # scraper.scrape_products(category_url, max_products=10)
    # scraper.save_to_excel()

if __name__ == "__main__":
    main()