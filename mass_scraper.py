#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Scraper Masivo para Nafarrate.com
Automatiza la extracción de todos los productos por categorías
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import re
import time
import logging
from urllib.parse import urljoin, urlparse, parse_qs
from typing import Dict, List, Optional, Set
import json
from datetime import datetime
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

# Configuración de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('mass_scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class MassProductScraper:
    def __init__(self, base_url: str = "https://www.nafarrate.com"):
        self.base_url = base_url
        self.products_data = []
        self.processed_urls = set()
        self.failed_urls = []
        self.lock = threading.Lock()
        
        # Configurar session con pool de conexiones
        self.session = requests.Session()
        adapter = requests.adapters.HTTPAdapter(
            pool_connections=10,
            pool_maxsize=20,
            max_retries=3
        )
        self.session.mount('http://', adapter)
        self.session.mount('https://', adapter)
        
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'es-ES,es;q=0.8,en-US;q=0.5,en;q=0.3',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Cache-Control': 'no-cache',
        })
    
    def get_categories(self) -> List[Dict[str, str]]:
        """Obtiene todas las categorías disponibles"""
        categories = []
        
        try:
            # URLs principales para explorar
            main_urls = [
                f"{self.base_url}/diagnostico-fisico",
                f"{self.base_url}/cuidado-en-casa",
                f"{self.base_url}/especialidades",
                f"{self.base_url}/hospital"
            ]
            
            for main_url in main_urls:
                try:
                    response = self.session.get(main_url, timeout=10)
                    response.raise_for_status()
                    soup = BeautifulSoup(response.content, 'html.parser')
                    
                    # Buscar enlaces de subcategorías
                    category_links = soup.find_all('a', href=re.compile(r'/(categoria|category|listado)'))
                    
                    for link in category_links:
                        href = link.get('href')
                        text = link.get_text(strip=True)
                        
                        if href and text and len(text) > 2:
                            full_url = urljoin(self.base_url, href)
                            categories.append({
                                'name': text,
                                'url': full_url,
                                'parent': main_url.split('/')[-1]
                            })
                    
                    time.sleep(0.5)
                    
                except requests.RequestException as e:
                    logger.error(f"Error obteniendo categorías de {main_url}: {e}")
                    continue
            
            # Agregar categorías de marcas populares
            popular_brands = [
                'welch-allyn', 'omron', '3m', 'littmann', 'medline',
                'cardinal-health', 'mckesson', 'bd', 'covidien', 'teleflex'
            ]
            
            for brand in popular_brands:
                categories.append({
                    'name': brand.replace('-', ' ').title(),
                    'url': f"{self.base_url}/listado-marcas/marca/{brand}/",
                    'parent': 'marcas'
                })
            
            logger.info(f"Encontradas {len(categories)} categorías")
            return categories
            
        except Exception as e:
            logger.error(f"Error obteniendo categorías: {e}")
            return []
    
    def get_products_from_category(self, category_url: str, max_pages: int = None) -> List[str]:
        """Obtiene todos los productos de una categoría específica"""
        product_urls = set()
        page = 1
        consecutive_empty_pages = 0
        
        while consecutive_empty_pages < 3:  # Parar después de 3 páginas vacías consecutivas
            if max_pages and page > max_pages:
                break
            
            # Construir URL de página
            if '?' in category_url:
                page_url = f"{category_url}&page={page}" if page > 1 else category_url
            else:
                page_url = f"{category_url}?page={page}" if page > 1 else category_url
            
            try:
                response = self.session.get(page_url, timeout=15)
                response.raise_for_status()
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Múltiples selectores para encontrar productos
                product_selectors = [
                    'a[href*="/producto/"]',
                    'a[href*="/product/"]',
                    '.product-item a',
                    '.product a',
                    'a.product-link',
                    '.product-name a',
                    '.item a[href*="producto"]'
                ]
                
                page_products = set()
                for selector in product_selectors:
                    elements = soup.select(selector)
                    for element in elements:
                        href = element.get('href')
                        if href and ('/producto/' in href or '/product/' in href):
                            full_url = urljoin(self.base_url, href)
                            page_products.add(full_url)
                            product_urls.add(full_url)
                
                if not page_products:
                    consecutive_empty_pages += 1
                    logger.warning(f"Página vacía {page} en {category_url}")
                else:
                    consecutive_empty_pages = 0
                    logger.info(f"Página {page}: {len(page_products)} productos encontrados")
                
                page += 1
                time.sleep(0.3)  # Pausa más corta entre páginas
                
            except requests.RequestException as e:
                logger.error(f"Error en página {page} de {category_url}: {e}")
                consecutive_empty_pages += 1
                time.sleep(1)
            except Exception as e:
                logger.error(f"Error procesando página {page}: {e}")
                break
        
        logger.info(f"Categoría completada: {len(product_urls)} productos únicos")
        return list(product_urls)
    
    def extract_product_data(self, product_url: str) -> Optional[Dict]:
        """Extrae datos de un producto específico"""
        try:
            response = self.session.get(product_url, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extraer título con múltiples selectores
            title = "N/A"
            title_selectors = [
                'h1.product-title',
                '.product-name h1',
                'h1',
                '.product-title',
                '.product-name',
                '[class*="title"] h1',
                '[class*="name"] h1'
            ]
            
            for selector in title_selectors:
                element = soup.select_one(selector)
                if element and element.get_text(strip=True):
                    title = element.get_text(strip=True)
                    break
            
            # Extraer precio con múltiples selectores
            price = "N/A"
            price_original = "N/A"
            price_selectors = [
                '#price-old',
                '.price-new',
                '.price',
                '[id*="price"]',
                '[class*="price"]',
                '.product-price',
                '.precio'
            ]
            
            for selector in price_selectors:
                element = soup.select_one(selector)
                if element and element.get_text(strip=True):
                    price_text = element.get_text(strip=True)
                    if price_text and '$' in price_text:
                        price_original = price_text
                        price = re.sub(r'[^\d.,]', '', price_text)
                        break
            
            # Extraer datos de descripción
            marca = "N/A"
            mpn = "N/A"
            codigo = "N/A"
            disponibilidad = "N/A"
            
            # Buscar descripción en múltiples ubicaciones
            description_selectors = [
                '.description',
                '.product-info',
                '.product-details',
                '.product-description',
                '[class*="description"]',
                '[class*="info"]'
            ]
            
            description_html = ""
            for selector in description_selectors:
                element = soup.select_one(selector)
                if element:
                    description_html = str(element)
                    break
            
            if description_html:
                # Extraer marca
                marca_patterns = [
                    r'Marca:</span>\s*<a[^>]*>([^<]+)</a>',
                    r'Marca:</span>\s*([^<\n]+)',
                    r'Brand:</span>\s*<a[^>]*>([^<]+)</a>',
                    r'Brand:</span>\s*([^<\n]+)'
                ]
                
                for pattern in marca_patterns:
                    match = re.search(pattern, description_html, re.IGNORECASE)
                    if match:
                        marca = match.group(1).strip()
                        break
                
                # Extraer MPN
                mpn_patterns = [
                    r'MPN:</span>\s*([^<\n]+)',
                    r'Model:</span>\s*([^<\n]+)',
                    r'Modelo:</span>\s*([^<\n]+)'
                ]
                
                for pattern in mpn_patterns:
                    match = re.search(pattern, description_html, re.IGNORECASE)
                    if match:
                        mpn = match.group(1).strip()
                        break
                
                # Extraer Código
                codigo_patterns = [
                    r'Código:</span>\s*([^<\n]+)',
                    r'Code:</span>\s*([^<\n]+)',
                    r'SKU:</span>\s*([^<\n]+)'
                ]
                
                for pattern in codigo_patterns:
                    match = re.search(pattern, description_html, re.IGNORECASE)
                    if match:
                        codigo = match.group(1).strip()
                        break
                
                # Extraer Disponibilidad
                disp_patterns = [
                    r'Disponibilidad:</span>\s*([^<\n]+)',
                    r'Availability:</span>\s*([^<\n]+)',
                    r'Stock:</span>\s*([^<\n]+)'
                ]
                
                for pattern in disp_patterns:
                    match = re.search(pattern, description_html, re.IGNORECASE)
                    if match:
                        disponibilidad = match.group(1).strip()
                        break
            
            # Extraer categoría desde breadcrumbs
            categoria = "N/A"
            breadcrumb_selectors = [
                '.breadcrumb',
                'nav.breadcrumb',
                '.navigation',
                '[class*="breadcrumb"]',
                '.nav-path'
            ]
            
            for selector in breadcrumb_selectors:
                breadcrumb = soup.select_one(selector)
                if breadcrumb:
                    links = breadcrumb.find_all('a')
                    if len(links) > 1:
                        categoria = links[-2].get_text(strip=True)
                        break
            
            # Extraer imágenes
            imagenes = []
            img_selectors = [
                '.product-image img',
                '.product-photo img',
                '.gallery img',
                '[class*="image"] img'
            ]
            
            for selector in img_selectors:
                imgs = soup.select(selector)
                for img in imgs[:3]:  # Máximo 3 imágenes
                    src = img.get('src') or img.get('data-src')
                    if src:
                        imagenes.append(urljoin(self.base_url, src))
            
            product_data = {
                'titulo': title,
                'precio': price,
                'precio_original': price_original,
                'marca': marca,
                'mpn': mpn,
                'codigo': codigo,
                'disponibilidad': disponibilidad,
                'categoria': categoria,
                'url': product_url,
                'imagenes': ', '.join(imagenes) if imagenes else "N/A",
                'fecha_extraccion': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
            return product_data
            
        except requests.RequestException as e:
            logger.error(f"Error de conexión en {product_url}: {e}")
            return None
        except Exception as e:
            logger.error(f"Error procesando {product_url}: {e}")
            return None
    
    def process_product_batch(self, product_urls: List[str]) -> List[Dict]:
        """Procesa un lote de productos"""
        batch_results = []
        
        for url in product_urls:
            if url in self.processed_urls:
                continue
                
            product_data = self.extract_product_data(url)
            
            with self.lock:
                self.processed_urls.add(url)
                if product_data:
                    batch_results.append(product_data)
                    self.products_data.append(product_data)
                else:
                    self.failed_urls.append(url)
            
            time.sleep(0.1)  # Pausa muy corta entre productos
        
        return batch_results
    
    def scrape_all_categories(self, max_workers: int = 5, max_products_per_category: int = None) -> List[Dict]:
        """Scraping masivo de todas las categorías con threading"""
        logger.info("Iniciando scraping masivo de todas las categorías")
        
        # Obtener todas las categorías
        categories = self.get_categories()
        if not categories:
            logger.error("No se pudieron obtener categorías")
            return []
        
        all_product_urls = set()
        
        # Recopilar URLs de productos de todas las categorías
        for i, category in enumerate(categories, 1):
            logger.info(f"Procesando categoría {i}/{len(categories)}: {category['name']}")
            
            try:
                category_products = self.get_products_from_category(
                    category['url'], 
                    max_pages=10 if max_products_per_category else None
                )
                
                if max_products_per_category:
                    category_products = category_products[:max_products_per_category]
                
                all_product_urls.update(category_products)
                logger.info(f"Categoría {category['name']}: {len(category_products)} productos")
                
                # Guardar progreso cada 5 categorías
                if i % 5 == 0:
                    self.save_progress(f"progreso_categorias_{i}.json")
                
                time.sleep(1)  # Pausa entre categorías
                
            except Exception as e:
                logger.error(f"Error procesando categoría {category['name']}: {e}")
                continue
        
        all_product_urls = list(all_product_urls)
        logger.info(f"Total de productos únicos encontrados: {len(all_product_urls)}")
        
        # Procesar productos en paralelo
        batch_size = 20
        batches = [all_product_urls[i:i+batch_size] for i in range(0, len(all_product_urls), batch_size)]
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_batch = {executor.submit(self.process_product_batch, batch): batch for batch in batches}
            
            for i, future in enumerate(as_completed(future_to_batch), 1):
                try:
                    batch_results = future.result()
                    logger.info(f"Lote {i}/{len(batches)} completado: {len(batch_results)} productos procesados")
                    
                    # Guardar progreso cada 10 lotes
                    if i % 10 == 0:
                        self.save_to_excel(f"productos_progreso_lote_{i}.xlsx")
                        
                except Exception as e:
                    logger.error(f"Error en lote {i}: {e}")
        
        logger.info(f"Scraping completado: {len(self.products_data)} productos extraídos")
        logger.info(f"URLs fallidas: {len(self.failed_urls)}")
        
        return self.products_data
    
    def save_progress(self, filename: str):
        """Guarda el progreso actual en JSON"""
        progress_data = {
            'products_data': self.products_data,
            'processed_urls': list(self.processed_urls),
            'failed_urls': self.failed_urls,
            'timestamp': datetime.now().isoformat()
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(progress_data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Progreso guardado en {filename}")
    
    def load_progress(self, filename: str):
        """Carga progreso previo"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                progress_data = json.load(f)
            
            self.products_data = progress_data.get('products_data', [])
            self.processed_urls = set(progress_data.get('processed_urls', []))
            self.failed_urls = progress_data.get('failed_urls', [])
            
            logger.info(f"Progreso cargado: {len(self.products_data)} productos, {len(self.processed_urls)} URLs procesadas")
            
        except FileNotFoundError:
            logger.info(f"Archivo de progreso {filename} no encontrado, iniciando desde cero")
        except Exception as e:
            logger.error(f"Error cargando progreso: {e}")
    
    def save_to_excel(self, filename: str = "productos_masivos.xlsx"):
        """Guarda todos los datos en Excel con formato mejorado"""
        if not self.products_data:
            logger.warning("No hay datos para guardar")
            return
        
        df = pd.DataFrame(self.products_data)
        
        # Limpiar y formatear datos
        df['precio_numerico'] = pd.to_numeric(df['precio'].str.replace(',', '.'), errors='coerce')
        df['tiene_precio'] = df['precio_numerico'].notna()
        
        # Crear archivo Excel con múltiples hojas
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            # Hoja principal con todos los productos
            df.to_excel(writer, sheet_name='Todos_los_Productos', index=False)
            
            # Hoja con productos con precio
            df_con_precio = df[df['tiene_precio']].copy()
            if not df_con_precio.empty:
                df_con_precio.to_excel(writer, sheet_name='Con_Precio', index=False)
            
            # Hoja por marca (top 10)
            marcas_top = df['marca'].value_counts().head(10)
            for marca in marcas_top.index:
                if marca != 'N/A':
                    df_marca = df[df['marca'] == marca].copy()
                    sheet_name = re.sub(r'[^\w\s-]', '', marca)[:31]  # Límite de Excel
                    df_marca.to_excel(writer, sheet_name=sheet_name, index=False)
            
            # Hoja de estadísticas
            stats = {
                'Total_Productos': len(df),
                'Con_Precio': len(df_con_precio),
                'Sin_Precio': len(df) - len(df_con_precio),
                'Marcas_Unicas': df['marca'].nunique(),
                'Categorias_Unicas': df['categoria'].nunique(),
                'URLs_Fallidas': len(self.failed_urls)
            }
            
            stats_df = pd.DataFrame(list(stats.items()), columns=['Metrica', 'Valor'])
            stats_df.to_excel(writer, sheet_name='Estadisticas', index=False)
        
        logger.info(f"Datos guardados en {filename}")
        logger.info(f"Total de productos: {len(self.products_data)}")
        
        # Guardar backup en JSON
        json_filename = filename.replace('.xlsx', '_backup.json')
        with open(json_filename, 'w', encoding='utf-8') as f:
            json.dump(self.products_data, f, ensure_ascii=False, indent=2)
        
        # Guardar URLs fallidas
        if self.failed_urls:
            failed_filename = filename.replace('.xlsx', '_failed_urls.txt')
            with open(failed_filename, 'w', encoding='utf-8') as f:
                for url in self.failed_urls:
                    f.write(f"{url}\n")
            logger.info(f"URLs fallidas guardadas en {failed_filename}")

# Función principal
def main():
    scraper = MassProductScraper()
    
    try:
        # Cargar progreso previo si existe
        scraper.load_progress('progreso_scraping.json')
        
        # Iniciar scraping masivo
        logger.info("=== INICIANDO SCRAPING MASIVO ===")
        
        # Configuración
        max_workers = 3  # Número de hilos paralelos
        max_products_per_category = 200  # Límite por categoría (None para sin límite)
        
        # Ejecutar scraping
        products = scraper.scrape_all_categories(
            max_workers=max_workers,
            max_products_per_category=max_products_per_category
        )
        
        # Guardar resultados finales
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        final_filename = f"productos_nafarrate_{timestamp}.xlsx"
        scraper.save_to_excel(final_filename)
        
        # Guardar progreso final
        scraper.save_progress(f"progreso_final_{timestamp}.json")
        
        logger.info("=== SCRAPING COMPLETADO ===")
        logger.info(f"Productos extraídos: {len(products)}")
        logger.info(f"Archivo final: {final_filename}")
        
    except KeyboardInterrupt:
        logger.info("Scraping interrumpido por el usuario")
        scraper.save_progress('progreso_interrumpido.json')
        scraper.save_to_excel('productos_interrumpido.xlsx')
    except Exception as e:
        logger.error(f"Error en scraping masivo: {e}")
        scraper.save_progress('progreso_error.json')
        scraper.save_to_excel('productos_error.xlsx')
    finally:
        scraper.session.close()

if __name__ == "__main__":
    main()