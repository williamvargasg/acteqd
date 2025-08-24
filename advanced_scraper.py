#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Scraper Avanzado de productos para Nafarrate.com
Incluye Selenium para contenido dinámico y extracción mejorada
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import re
import time
import logging
from urllib.parse import urljoin, urlparse
from typing import Dict, List, Optional
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
import json
from datetime import datetime

# Configuración de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('advanced_scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class AdvancedProductScraper:
    def __init__(self, base_url: str = "https://www.nafarrate.com", use_selenium: bool = False):
        self.base_url = base_url
        self.use_selenium = use_selenium
        self.products_data = []
        
        # Configurar requests session
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'es-ES,es;q=0.8,en-US;q=0.5,en;q=0.3',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
        # Configurar Selenium si es necesario
        self.driver = None
        if use_selenium:
            self._setup_selenium()
    
    def _setup_selenium(self):
        """Configura el driver de Selenium"""
        try:
            chrome_options = Options()
            chrome_options.add_argument('--headless')  # Ejecutar en modo headless
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--window-size=1920,1080')
            chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36')
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            logger.info("Selenium WebDriver configurado correctamente")
        except Exception as e:
            logger.error(f"Error configurando Selenium: {e}")
            self.use_selenium = False
    
    def extract_product_data_selenium(self, product_url: str) -> Optional[Dict]:
        """Extrae datos usando Selenium para contenido dinámico"""
        if not self.driver:
            return self.extract_product_data_requests(product_url)
        
        try:
            self.driver.get(product_url)
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Esperar a que se cargue el contenido dinámico
            time.sleep(2)
            
            # Extraer título
            title = "N/A"
            try:
                title_element = self.driver.find_element(By.CSS_SELECTOR, "h1.product-title, .product-name h1, h1")
                title = title_element.text.strip()
            except NoSuchElementException:
                logger.warning(f"No se encontró título en {product_url}")
            
            # Extraer precio
            price = "N/A"
            price_selectors = [
                "#price-old",
                ".price-new",
                ".price",
                "[id*='price']",
                "[class*='price']"
            ]
            
            for selector in price_selectors:
                try:
                    price_element = self.driver.find_element(By.CSS_SELECTOR, selector)
                    price = price_element.text.strip()
                    if price and price != "N/A":
                        break
                except NoSuchElementException:
                    continue
            
            # Limpiar precio
            price_clean = re.sub(r'[^\d.,]', '', price) if price != "N/A" else "N/A"
            
            # Extraer datos de descripción
            marca = "N/A"
            mpn = "N/A"
            codigo = "N/A"
            disponibilidad = "N/A"
            
            try:
                description_element = self.driver.find_element(By.CSS_SELECTOR, ".description, .product-info, .product-details")
                description_html = description_element.get_attribute('innerHTML')
                
                # Extraer marca
                marca_match = re.search(r'Marca:</span>\s*<a[^>]*>([^<]+)</a>', description_html, re.IGNORECASE)
                if marca_match:
                    marca = marca_match.group(1).strip()
                
                # Extraer MPN
                mpn_match = re.search(r'MPN:</span>\s*([^<\n]+)', description_html, re.IGNORECASE)
                if mpn_match:
                    mpn = mpn_match.group(1).strip()
                
                # Extraer Código
                codigo_match = re.search(r'Código:</span>\s*([^<\n]+)', description_html, re.IGNORECASE)
                if codigo_match:
                    codigo = codigo_match.group(1).strip()
                
                # Extraer Disponibilidad
                disp_match = re.search(r'Disponibilidad:</span>\s*([^<\n]+)', description_html, re.IGNORECASE)
                if disp_match:
                    disponibilidad = disp_match.group(1).strip()
                    
            except NoSuchElementException:
                logger.warning(f"No se encontró descripción en {product_url}")
            
            # Extraer categoría
            categoria = "N/A"
            try:
                breadcrumb_elements = self.driver.find_elements(By.CSS_SELECTOR, ".breadcrumb a, nav a, .navigation a")
                if len(breadcrumb_elements) > 1:
                    categoria = breadcrumb_elements[-2].text.strip()
            except NoSuchElementException:
                pass
            
            product_data = {
                'titulo': title,
                'precio': price_clean,
                'precio_original': price,
                'marca': marca,
                'mpn': mpn,
                'codigo': codigo,
                'disponibilidad': disponibilidad,
                'categoria': categoria,
                'url': product_url,
                'fecha_extraccion': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
            logger.info(f"Datos extraídos con Selenium: {title}")
            return product_data
            
        except TimeoutException:
            logger.error(f"Timeout al cargar {product_url}")
            return None
        except Exception as e:
            logger.error(f"Error con Selenium en {product_url}: {e}")
            return None
    
    def extract_product_data_requests(self, product_url: str) -> Optional[Dict]:
        """Extrae datos usando requests y BeautifulSoup"""
        try:
            response = self.session.get(product_url, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extraer título del producto
            title_selectors = ['h1.product-title', '.product-name h1', 'h1', '.product-title']
            title = "N/A"
            for selector in title_selectors:
                title_element = soup.select_one(selector)
                if title_element:
                    title = title_element.get_text(strip=True)
                    break
            
            # Extraer precio con múltiples selectores
            price_selectors = ['#price-old', '.price-new', '.price', '[id*="price"]']
            price = "N/A"
            for selector in price_selectors:
                price_element = soup.select_one(selector)
                if price_element:
                    price = price_element.get_text(strip=True)
                    break
            
            # Limpiar precio
            price_clean = re.sub(r'[^\d.,]', '', price) if price != "N/A" else "N/A"
            
            # Extraer datos de la descripción
            description_div = soup.find('div', class_='description')
            marca = "N/A"
            mpn = "N/A"
            codigo = "N/A"
            disponibilidad = "N/A"
            
            if description_div:
                description_text = str(description_div)
                
                # Extraer marca
                marca_link = description_div.find('a', href=re.compile(r'/listado-marcas/marca/'))
                if marca_link:
                    marca = marca_link.get_text(strip=True)
                
                # Extraer MPN
                mpn_match = re.search(r'MPN:</span>\s*([^<\n]+)', description_text, re.IGNORECASE)
                if mpn_match:
                    mpn = mpn_match.group(1).strip()
                
                # Extraer Código
                codigo_match = re.search(r'Código:</span>\s*([^<\n]+)', description_text, re.IGNORECASE)
                if codigo_match:
                    codigo = codigo_match.group(1).strip()
                
                # Extraer Disponibilidad
                disp_match = re.search(r'Disponibilidad:</span>\s*([^<\n]+)', description_text, re.IGNORECASE)
                if disp_match:
                    disponibilidad = disp_match.group(1).strip()
            
            # Extraer categoría desde breadcrumbs
            categoria = "N/A"
            breadcrumb_selectors = ['.breadcrumb', 'nav.breadcrumb', '.navigation']
            for selector in breadcrumb_selectors:
                breadcrumb = soup.select_one(selector)
                if breadcrumb:
                    links = breadcrumb.find_all('a')
                    if len(links) > 1:
                        categoria = links[-2].get_text(strip=True)
                        break
            
            product_data = {
                'titulo': title,
                'precio': price_clean,
                'precio_original': price,
                'marca': marca,
                'mpn': mpn,
                'codigo': codigo,
                'disponibilidad': disponibilidad,
                'categoria': categoria,
                'url': product_url,
                'fecha_extraccion': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
            logger.info(f"Datos extraídos con requests: {title}")
            return product_data
            
        except requests.RequestException as e:
            logger.error(f"Error de requests en {product_url}: {e}")
            return None
        except Exception as e:
            logger.error(f"Error general en {product_url}: {e}")
            return None
    
    def extract_product_data(self, product_url: str) -> Optional[Dict]:
        """Método principal para extraer datos"""
        if self.use_selenium:
            return self.extract_product_data_selenium(product_url)
        else:
            return self.extract_product_data_requests(product_url)
    
    def get_all_product_links(self, start_url: str, max_pages: int = None) -> List[str]:
        """Obtiene todos los enlaces de productos navegando por páginas"""
        product_links = set()  # Usar set para evitar duplicados
        page = 1
        
        while True:
            if max_pages and page > max_pages:
                break
            
            # Construir URL de página
            if '?' in start_url:
                page_url = f"{start_url}&page={page}" if page > 1 else start_url
            else:
                page_url = f"{start_url}?page={page}" if page > 1 else start_url
            
            logger.info(f"Procesando página {page}: {page_url}")
            
            try:
                response = self.session.get(page_url, timeout=10)
                response.raise_for_status()
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Buscar enlaces de productos con múltiples selectores
                product_selectors = [
                    'a[href*="/producto/"]',
                    'a[href*="/product/"]',
                    '.product-item a',
                    '.product a',
                    'a.product-link'
                ]
                
                found_products = False
                for selector in product_selectors:
                    elements = soup.select(selector)
                    if elements:
                        found_products = True
                        for element in elements:
                            href = element.get('href')
                            if href and ('/producto/' in href or '/product/' in href):
                                full_url = urljoin(self.base_url, href)
                                product_links.add(full_url)
                        break
                
                if not found_products:
                    logger.info(f"No se encontraron más productos en la página {page}")
                    break
                
                logger.info(f"Página {page}: {len(soup.select(product_selectors[0]))} productos encontrados")
                page += 1
                time.sleep(1)  # Pausa entre páginas
                
            except requests.RequestException as e:
                logger.error(f"Error al acceder a la página {page}: {e}")
                break
            except Exception as e:
                logger.error(f"Error procesando página {page}: {e}")
                break
        
        product_links_list = list(product_links)
        logger.info(f"Total de productos únicos encontrados: {len(product_links_list)}")
        return product_links_list
    
    def scrape_all_products(self, start_url: str, max_products: int = None, max_pages: int = None) -> List[Dict]:
        """Scraping completo de productos"""
        logger.info(f"Iniciando scraping masivo desde: {start_url}")
        
        # Obtener todos los enlaces de productos
        product_links = self.get_all_product_links(start_url, max_pages)
        
        if max_products:
            product_links = product_links[:max_products]
        
        logger.info(f"Procesando {len(product_links)} productos...")
        
        # Extraer datos de cada producto
        for i, product_url in enumerate(product_links, 1):
            logger.info(f"Procesando producto {i}/{len(product_links)}: {product_url}")
            
            product_data = self.extract_product_data(product_url)
            if product_data:
                self.products_data.append(product_data)
            
            # Pausa entre requests
            time.sleep(0.5)
            
            # Guardar progreso cada 50 productos
            if i % 50 == 0:
                self.save_progress(f"productos_progreso_{i}.xlsx")
        
        return self.products_data
    
    def save_progress(self, filename: str):
        """Guarda el progreso actual"""
        if self.products_data:
            df = pd.DataFrame(self.products_data)
            df.to_excel(filename, index=False)
            logger.info(f"Progreso guardado en {filename} - {len(self.products_data)} productos")
    
    def save_to_excel(self, filename: str = "productos_extraidos.xlsx"):
        """Guarda los datos finales en Excel"""
        if not self.products_data:
            logger.warning("No hay datos para guardar")
            return
        
        df = pd.DataFrame(self.products_data)
        
        # Crear un archivo Excel con formato mejorado
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Productos', index=False)
            
            # Obtener el workbook y worksheet
            workbook = writer.book
            worksheet = writer.sheets['Productos']
            
            # Ajustar ancho de columnas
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
        
        logger.info(f"Datos guardados en {filename}")
        logger.info(f"Total de productos extraídos: {len(self.products_data)}")
        
        # Guardar también en JSON para backup
        json_filename = filename.replace('.xlsx', '.json')
        with open(json_filename, 'w', encoding='utf-8') as f:
            json.dump(self.products_data, f, ensure_ascii=False, indent=2)
        logger.info(f"Backup JSON guardado en {json_filename}")
    
    def close(self):
        """Cierra recursos"""
        if self.driver:
            self.driver.quit()
        self.session.close()

# Función principal
def main():
    # Configuración
    scraper = AdvancedProductScraper(use_selenium=False)  # Cambiar a True si necesitas Selenium
    
    try:
        # Test con producto individual
        test_url = "https://www.nafarrate.com/producto/estuche-diagnostico-recargable-welch-allyn-led-97200-cl"
        logger.info("Probando extracción de producto individual...")
        
        product_data = scraper.extract_product_data(test_url)
        if product_data:
            print("\n=== DATOS EXTRAÍDOS ===")
            for key, value in product_data.items():
                print(f"{key.upper()}: {value}")
        
        # Para scraping masivo, descomentar:
        # logger.info("Iniciando scraping masivo...")
        # category_url = "https://www.nafarrate.com/listado-marcas/marca/welch-allyn/"
        # scraper.scrape_all_products(category_url, max_products=100, max_pages=5)
        # scraper.save_to_excel("productos_nafarrate.xlsx")
        
    except KeyboardInterrupt:
        logger.info("Scraping interrumpido por el usuario")
    except Exception as e:
        logger.error(f"Error en main: {e}")
    finally:
        scraper.close()

if __name__ == "__main__":
    main()