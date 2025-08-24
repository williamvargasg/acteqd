#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para extraer productos de una categoría específica
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import json
import re
from datetime import datetime
import logging
import os
from urllib.parse import urljoin, urlparse
import time

# Configurar logging con codificación UTF-8
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('categoria_scraper.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class CategoriaScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        # Desactivar verificación SSL temporalmente
        self.session.verify = False
        import urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        self.productos = []
        self.base_url = 'https://www.nafarrate.com'
    
    def extraer_productos_categoria(self, url_categoria, max_paginas=None):
        """Extrae todos los productos de una categoría con detección automática de páginas"""
        logger.info(f"Iniciando extracción de categoría: {url_categoria}")
        
        productos_encontrados = []
        pagina = 1
        paginas_sin_productos = 0
        max_paginas_sin_productos = 3  # Parar después de 3 páginas consecutivas sin productos
        
        # Si no se especifica max_paginas, usar un límite alto pero razonable
        if max_paginas is None:
            max_paginas = 50  # Límite de seguridad
        
        while pagina <= max_paginas and paginas_sin_productos < max_paginas_sin_productos:
            # Construir URL de página
            if pagina == 1:
                url_pagina = url_categoria
            else:
                # Probar diferentes formatos de paginación
                if '?' in url_categoria:
                    url_pagina = f"{url_categoria}&page={pagina}"
                else:
                    url_pagina = f"{url_categoria}/page/{pagina}/"
            
            logger.info(f"Procesando página {pagina}: {url_pagina}")
            
            try:
                response = self.session.get(url_pagina, timeout=10)
                response.raise_for_status()
                
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Buscar productos en la página
                productos_pagina = self.extraer_productos_de_pagina(soup, url_pagina)
                
                if not productos_pagina:
                    paginas_sin_productos += 1
                    logger.info(f"No se encontraron productos en página {pagina}. Páginas consecutivas sin productos: {paginas_sin_productos}")
                    if paginas_sin_productos >= max_paginas_sin_productos:
                        logger.info(f"Finalizando extracción después de {paginas_sin_productos} páginas consecutivas sin productos.")
                        break
                else:
                    paginas_sin_productos = 0  # Resetear contador
                    productos_encontrados.extend(productos_pagina)
                    logger.info(f"Encontrados {len(productos_pagina)} productos en página {pagina}")
                
                # Pausa entre páginas
                time.sleep(1)
                pagina += 1
                
            except requests.exceptions.RequestException as e:
                logger.error(f"Error al acceder a página {pagina}: {e}")
                paginas_sin_productos += 1
                if paginas_sin_productos >= max_paginas_sin_productos:
                    break
                pagina += 1
        
        logger.info(f"Total productos encontrados: {len(productos_encontrados)} en {pagina-1} páginas procesadas")
        return productos_encontrados
    
    def extraer_productos_de_pagina(self, soup, url_pagina):
        """Extrae URLs de productos de una página de categoría"""
        productos = []
        
        # Selectores comunes para productos
        selectores_producto = [
            'article.product',
            '.product-item',
            '.woocommerce-LoopProduct-link',
            'a[href*="/producto/"]',
            '.product-title a',
            '.wc-block-grid__product a'
        ]
        
        for selector in selectores_producto:
            elementos = soup.select(selector)
            if elementos:
                logger.info(f"Usando selector: {selector} - Encontrados {len(elementos)} elementos")
                
                for elemento in elementos:
                    # Extraer URL del producto
                    if elemento.name == 'a':
                        url_producto = elemento.get('href')
                    else:
                        link = elemento.find('a')
                        url_producto = link.get('href') if link else None
                    
                    if url_producto:
                        # Convertir a URL absoluta
                        url_producto = urljoin(self.base_url, url_producto)
                        
                        # Extraer título básico
                        titulo = self.extraer_titulo_basico(elemento)
                        
                        productos.append({
                            'url': url_producto,
                            'titulo_basico': titulo,
                            'pagina_origen': url_pagina
                        })
                
                break  # Si encontramos productos con un selector, no probar otros
        
        # Eliminar duplicados
        urls_vistas = set()
        productos_unicos = []
        for producto in productos:
            if producto['url'] not in urls_vistas:
                urls_vistas.add(producto['url'])
                productos_unicos.append(producto)
        
        return productos_unicos
    
    def extraer_titulo_basico(self, elemento):
        """Extrae título básico del elemento producto"""
        # Intentar diferentes selectores para el título
        selectores_titulo = [
            '.woocommerce-loop-product__title',
            '.product-title',
            'h2',
            'h3',
            '.entry-title',
            'a'
        ]
        
        for selector in selectores_titulo:
            titulo_elem = elemento.select_one(selector)
            if titulo_elem:
                return titulo_elem.get_text(strip=True)
        
        return "Título no encontrado"
    
    def extraer_datos_producto(self, url_producto):
        """Extrae datos detallados de un producto individual"""
        try:
            response = self.session.get(url_producto, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extraer precios según la nueva lógica
            precio_especial = self.extraer_precio_especial(soup)
            precio_normal = self.extraer_precio_normal(soup)
            precio_anterior = self.extraer_precio_anterior(soup)
            
            # El precio actual es el precio especial si existe, sino el normal
            precio_actual = precio_especial if precio_especial != "N/A" else precio_normal
            
            # Calcular descuento solo cuando existe precio especial
            if precio_especial != "N/A" and precio_anterior != "N/A":
                # Cuando hay precio especial, el descuento se calcula entre precio_anterior y precio_especial
                descuento_porcentaje = self.calcular_descuento_porcentaje(precio_especial, precio_anterior)
            else:
                descuento_porcentaje = "N/A"
            
            # Extraer MPN manteniendo formato numérico cuando sea posible
            mpn = self.extraer_mpn(soup)
            
            datos = {
                'url': url_producto,
                'titulo': self.extraer_titulo(soup),
                'precio': precio_actual,
                'precio_anterior': precio_anterior,
                'descuento_porcentaje': descuento_porcentaje,
                'marca': self.extraer_marca(soup),
                'mpn': mpn,
                'codigo': self.extraer_codigo(soup),
                'disponibilidad': self.extraer_disponibilidad(soup),
                'descripcion': self.extraer_descripcion(soup),
                'categoria': self.extraer_categoria(soup)
            }
            
            return datos
            
        except Exception as e:
            logger.error(f"Error al extraer datos de {url_producto}: {e}")
            return None
    
    def extraer_titulo(self, soup):
        selectores = ['.product_title', 'h1.entry-title', 'h1', '.product-title']
        for selector in selectores:
            elemento = soup.select_one(selector)
            if elemento:
                return elemento.get_text(strip=True)
        return "N/A"
    
    def extraer_precio(self, soup):
        """Extrae el precio actual del producto (precio de venta efectivo)"""
        try:
            # Primero buscar si hay precio especial (promoción/oferta)
            precio_especial = self.extraer_precio_especial(soup)
            if precio_especial != "N/A":
                return precio_especial
            
            # Si no hay precio especial, buscar precio normal
            precio_normal = self.extraer_precio_normal(soup)
            return precio_normal
            
        except Exception as e:
            logger.error(f"Error extrayendo precio: {e}")
            return "N/A"
    
    def extraer_precio_normal(self, soup):
        """Extrae el precio normal/regular del producto (price-new)"""
        try:
            # Selectores para precio normal - actualizados según estructura real
            selectores_normales = [
                '.price-new',  # Clase principal encontrada
                'span.price-new',
                '.price-box',  # Nuevo selector para elementos con precio
                'div.price-box',
                '.price span:first-child',  # Primer precio en contenedor .price
                '.price',  # Fallback general
                'span[id*="price-new"]',
                '#price-new',
                '.regular-price',
                '.woocommerce-Price-amount.amount',
                '.price .amount'
            ]
            
            for selector in selectores_normales:
                elemento = soup.select_one(selector)
                if elemento:
                    precio_text = elemento.get_text(strip=True)
                    # Limpiar texto y extraer números - remover MXN y otros caracteres
                    precio_limpio = re.sub(r'MXN|USD|EUR', '', precio_text)
                    precio_limpio = re.sub(r'[^\d.,]', '', precio_limpio.replace('$', '').replace(',', ''))
                    if precio_limpio and precio_limpio.replace('.', '').isdigit():
                        try:
                            precio_float = float(precio_limpio)
                            if precio_float > 0:  # Validar que sea un precio válido
                                return precio_float
                        except ValueError:
                            continue
            
            # Búsqueda por patrones en el HTML - mejorada
            page_html = str(soup)
            precio_patterns = [
                r'class="price-new"[^>]*>\$?([\d.,]+)',
                r'<span[^>]*class="[^"]*price-new[^"]*"[^>]*>\$?([\d.,]+)',
                r'id="price-new"[^>]*>\$?([\d.,]+)'
            ]
            
            for pattern in precio_patterns:
                matches = re.findall(pattern, page_html, re.IGNORECASE)
                for match in matches:
                    precio_limpio = re.sub(r'[^\d.]', '', match.strip().replace(',', ''))
                    if precio_limpio and precio_limpio.replace('.', '').isdigit():
                        try:
                            precio_float = float(precio_limpio)
                            if precio_float > 0:
                                return precio_float
                        except ValueError:
                            continue
            
            return "N/A"
            
        except Exception as e:
            logger.error(f"Error extrayendo precio normal: {e}")
            return "N/A"
    
    def extraer_precio_especial(self, soup):
        """Extrae el precio especial/promoción del producto (price-special)"""
        try:
            # Selectores para precio especial
            selectores_especial = [
                'span[id="price-special"]',
                '#price-special',
                '.price-special',
                '.special-price',
                '.sale-price',
                '.offer-price'
            ]
            
            for selector in selectores_especial:
                elemento = soup.select_one(selector)
                if elemento:
                    precio_text = elemento.get_text(strip=True)
                    # Limpiar texto: remover $, MXN, USD, EUR y otros caracteres
                    precio_limpio = re.sub(r'[^\d.,]', '', precio_text)
                    if precio_limpio:
                        try:
                            precio_float = float(precio_limpio.replace(',', '.'))
                            return precio_float
                        except ValueError:
                            continue
            
            # Búsqueda por patrones en el HTML - mejorada
            page_html = str(soup)
            precio_patterns = [
                r'id="price-special"[^>]*>\s*\$?([\d.,]+)',
                r'price-special[^>]*>\s*\$?([\d.,]+)',
                r'class="[^"]*price-special[^"]*"[^>]*>\s*\$?([\d.,]+)'
            ]
            
            for pattern in precio_patterns:
                matches = re.findall(pattern, page_html, re.IGNORECASE | re.DOTALL)
                for match in matches:
                    precio_limpio = re.sub(r'[^\d.,]', '', match.strip())
                    if precio_limpio:
                        try:
                            precio_float = float(precio_limpio.replace(',', '.'))
                            return precio_float
                        except ValueError:
                            continue
            
            return "N/A"
            
        except Exception as e:
            logger.error(f"Error extrayendo precio especial: {e}")
            return "N/A"
    
    def extraer_precio_anterior(self, soup):
        """Extrae el precio anterior del producto (precio tachado/old) - solo cuando hay precio especial"""
        try:
            # Selectores para precio anterior - actualizados según estructura real
            selectores_anterior = [
                '.price-old',  # Clase principal encontrada
                'span.price-old',
                '.price del',  # Precio tachado
                '.price .price-old',
                '.old-price',
                '.was-price',
                'span[id="price-old"]',
                '#price-old'
            ]
            
            for selector in selectores_anterior:
                elemento = soup.select_one(selector)
                if elemento:
                    precio_text = elemento.get_text(strip=True)
                    # Limpiar texto y extraer números
                    precio_limpio = re.sub(r'[^\d.,]', '', precio_text.replace('$', '').replace(',', ''))
                    if precio_limpio and precio_limpio.replace('.', '').isdigit():
                        try:
                            precio_float = float(precio_limpio)
                            if precio_float > 0:  # Validar que sea un precio válido
                                return precio_float
                        except ValueError:
                            continue
            
            # Búsqueda por patrones en el HTML - mejorada
            page_html = str(soup)
            precio_patterns = [
                r'class="price-old"[^>]*>\s*\$?([\d.,]+)',
                r'<span[^>]*class="[^"]*price-old[^"]*"[^>]*>\s*\$?([\d.,]+)',
                r'id="price-old"[^>]*>\s*\$?([\d.,]+)',
                r'price-old[^>]*>\s*\$?([\d.,]+)'
            ]
            
            for pattern in precio_patterns:
                matches = re.findall(pattern, page_html, re.IGNORECASE | re.DOTALL)
                for match in matches:
                    precio_limpio = re.sub(r'[^\d.]', '', match.strip().replace(',', ''))
                    if precio_limpio and precio_limpio.replace('.', '').isdigit():
                        try:
                            precio_float = float(precio_limpio)
                            if precio_float > 0:
                                return precio_float
                        except ValueError:
                            continue
            
            return "N/A"
            
        except Exception as e:
            logger.error(f"Error extrayendo precio anterior: {e}")
            return "N/A"
    
    def calcular_descuento_porcentaje(self, precio_actual, precio_anterior):
        """Calcula el porcentaje de descuento entre precio anterior y actual"""
        try:
            if precio_actual == "N/A" or precio_anterior == "N/A":
                return "N/A"
            
            # Manejar valores que ya son float o string
            if isinstance(precio_actual, (int, float)):
                precio_actual_float = float(precio_actual)
            else:
                precio_actual_float = float(str(precio_actual).replace(',', '.'))
            
            if isinstance(precio_anterior, (int, float)):
                precio_anterior_float = float(precio_anterior)
            else:
                precio_anterior_float = float(str(precio_anterior).replace(',', '.'))
            
            if precio_anterior_float == 0:
                return "N/A"
            
            # Calcular porcentaje de descuento
            descuento = ((precio_anterior_float - precio_actual_float) / precio_anterior_float) * 100
            
            # Validar que el descuento sea razonable (entre -100% y 100%)
            if descuento < -100 or descuento > 100:
                logging.warning(f"Descuento fuera de rango: {descuento:.2f}% (Precio actual: {precio_actual}, Precio anterior: {precio_anterior})")
                return "Error en cálculo"
            
            # Solo devolver descuento si es positivo (hay descuento real)
            if descuento > 0:
                return f"{descuento:.2f}%"
            else:
                return "N/A"
            
        except Exception as e:
            logging.error(f"Error calculando descuento: {e}")
            return "N/A"
    
    def extraer_marca(self, soup):
        # Buscar marca en la descripción HTML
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
            # Patrones específicos para Marca
            marca_patterns = [
                r'Marca:</span>\s*<a[^>]*>([^<]+)</a>',
                r'Marca:</span>\s*([^<\n]+)',
                r'Brand:</span>\s*<a[^>]*>([^<]+)</a>',
                r'Brand:</span>\s*([^<\n]+)'
            ]
            
            for pattern in marca_patterns:
                match = re.search(pattern, description_html, re.IGNORECASE)
                if match:
                    return match.group(1).strip()
        
        # Fallback: buscar en selectores tradicionales
        selectores = [
            '[data-marca]',
            '.product-brand',
            '.brand',
            '.marca'
        ]
        
        for selector in selectores:
            elemento = soup.select_one(selector)
            if elemento:
                return elemento.get_text(strip=True)
        
        return "N/A"
    
    def extraer_mpn(self, soup):
        # Buscar MPN en la descripción HTML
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
            # Patrones específicos para MPN
            mpn_patterns = [
                r'MPN:</span>\s*([^<\n]+)',
                r'Model:</span>\s*([^<\n]+)',
                r'Modelo:</span>\s*([^<\n]+)'
            ]
            
            for pattern in mpn_patterns:
                match = re.search(pattern, description_html, re.IGNORECASE)
                if match:
                    return match.group(1).strip()
        
        return "N/A"
    
    def extraer_codigo(self, soup):
        # Buscar código en la descripción HTML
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
            # Patrones específicos para Código
            codigo_patterns = [
                r'Código:</span>\s*([^<\n]+)',
                r'Code:</span>\s*([^<\n]+)',
                r'SKU:</span>\s*([^<\n]+)'
            ]
            
            for pattern in codigo_patterns:
                match = re.search(pattern, description_html, re.IGNORECASE)
                if match:
                    return match.group(1).strip()
        
        # Fallback: buscar en selectores tradicionales
        selectores = ['.sku', '[data-sku]', '.product-code']
        for selector in selectores:
            elemento = soup.select_one(selector)
            if elemento:
                return elemento.get_text(strip=True)
        
        return "N/A"
    
    def extraer_disponibilidad(self, soup):
        # Buscar disponibilidad en todo el HTML de la página
        page_html = str(soup)
        
        # Patrones específicos para Disponibilidad (más amplios)
        disp_patterns = [
            r'<span>Disponibilidad:</span>\s*([^<\n]+)',
            r'Disponibilidad:</span>\s*([^<\n]+)',
            r'<span>Availability:</span>\s*([^<\n]+)',
            r'Availability:</span>\s*([^<\n]+)',
            r'<span>Stock:</span>\s*([^<\n]+)',
            r'Stock:</span>\s*([^<\n]+)'
        ]
        
        for pattern in disp_patterns:
            match = re.search(pattern, page_html, re.IGNORECASE)
            if match:
                disponibilidad = match.group(1).strip()
                # Limpiar texto extraído
                disponibilidad = re.sub(r'<[^>]+>', '', disponibilidad)  # Remover tags HTML
                disponibilidad = disponibilidad.strip()
                if disponibilidad:
                    return disponibilidad
        
        # Buscar en selectores específicos de disponibilidad
        description_selectors = [
            '.description',
            '.product-info',
            '.product-details',
            '.product-description',
            '[class*="description"]',
            '[class*="info"]',
            '.entry-content'
        ]
        
        for selector in description_selectors:
            element = soup.select_one(selector)
            if element:
                element_html = str(element)
                for pattern in disp_patterns:
                    match = re.search(pattern, element_html, re.IGNORECASE)
                    if match:
                        disponibilidad = match.group(1).strip()
                        disponibilidad = re.sub(r'<[^>]+>', '', disponibilidad)
                        disponibilidad = disponibilidad.strip()
                        if disponibilidad:
                            return disponibilidad
        
        # Fallback: buscar en selectores tradicionales
        selectores = ['.stock', '.availability', '.in-stock', '.out-of-stock']
        for selector in selectores:
            elemento = soup.select_one(selector)
            if elemento:
                return elemento.get_text(strip=True)
        
        return "N/A"
    
    def extraer_descripcion(self, soup):
        selectores = ['.product-description', '.entry-content', '.product-details']
        
        for selector in selectores:
            elemento = soup.select_one(selector)
            if elemento:
                desc = elemento.get_text(strip=True)
                return desc[:500] + "..." if len(desc) > 500 else desc
        
        return "N/A"
    
    def extraer_categoria(self, soup):
        # Buscar breadcrumbs o categoría
        selectores = [
            '.breadcrumb',
            '.woocommerce-breadcrumb', 
            '.breadcrumb-trail',
            'nav.woocommerce-breadcrumb'
        ]
        
        for selector in selectores:
            elemento = soup.select_one(selector)
            if elemento:
                # Buscar enlaces dentro del breadcrumb
                enlaces = elemento.find_all('a')
                if enlaces:
                    # Tomar el penúltimo enlace (evitar "Inicio" y el producto actual)
                    enlaces_validos = []
                    for enlace in enlaces:
                        texto_enlace = enlace.get_text(strip=True)
                        href = enlace.get('href', '')
                        # Excluir "Inicio", "Home" y enlaces de productos individuales
                        if (texto_enlace and texto_enlace.lower() not in ['inicio', 'home'] and 
                            len(texto_enlace) < 50 and '/producto/' not in href):
                            enlaces_validos.append(texto_enlace)
                    
                    # Devolver el último enlace válido (que debería ser la categoría más específica)
                    if enlaces_validos:
                        return enlaces_validos[-1]
                
                # Si no hay enlaces, procesar el texto completo
                texto_completo = elemento.get_text(strip=True)
                
                # Dividir por palabras clave para extraer categorías
                # El patrón típico es: Inicio > Categoría1 > Categoría2 > ... > Producto
                texto_sin_inicio = re.sub(r'^Inicio\s*', '', texto_completo, flags=re.IGNORECASE)
                
                # Buscar patrones específicos conocidos
                patrones_categoria = [
                    r'Diagnostico fisico',
                    r'Estuches de diagnóstico',
                    r'Partes y accesorios',
                    r'[A-Z][a-z]+(?:\s+[a-z]+)*(?=\s*[A-Z]|$)'
                ]
                
                for patron in patrones_categoria:
                    matches = re.findall(patron, texto_sin_inicio, re.IGNORECASE)
                    for match in matches:
                        # Verificar que no sea el nombre del producto
                        palabras_producto = ['bateria', 'bascula', 'digital', 'recargable', 'color', 'negra', 'roja']
                        if (len(match) > 5 and len(match) < 50 and 
                            not any(palabra in match.lower() for palabra in palabras_producto)):
                            return match.title()
                
                # Si llegamos aquí, no encontramos categoría válida en este breadcrumb
                break
                
                # Método alternativo: buscar la primera categoría válida
                # Dividir por cambios de mayúsculas
                partes = re.findall(r'[A-Z][a-z]+(?:\s+[a-z]+)*', texto_sin_inicio)
                
                for parte in partes:
                    palabras_producto = ['bateria', 'bascula', 'digital', 'recargable', 'color', 'negra', 'roja']
                    if (len(parte) > 5 and len(parte) < 50 and 
                        not any(palabra in parte.lower() for palabra in palabras_producto)):
                        return parte
        
        # Búsqueda alternativa en la URL
        try:
            url_actual = soup.find('link', {'rel': 'canonical'})
            if url_actual and url_actual.get('href'):
                url = url_actual['href']
                if 'categoria-producto' in url:
                    categoria_url = url.split('categoria-producto/')[-1].split('/')[0]
                    return categoria_url.replace('-', ' ').title()
        except:
            pass
        
        return "Diagnóstico físico"  # Valor por defecto para esta categoría específica
    
    def guardar_resultados(self, productos, nombre_categoria):
        """Guarda los resultados en diferentes formatos con codificación UTF-8"""
        if not productos:
            logger.warning("No hay productos para guardar")
            return
        
        # Crear directorio de resultados
        os.makedirs('resultados', exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        nombre_base = f"categoria_{nombre_categoria}_{timestamp}"
        
        # Crear DataFrame con codificación correcta
        df = pd.DataFrame(productos)
        
        # Reordenar columnas para mejor presentación
        columnas_ordenadas = [
            'url', 'titulo', 'precio', 'precio_anterior', 'descuento_porcentaje',
            'marca', 'mpn', 'codigo', 'disponibilidad', 'descripcion', 
            'categoria', 'titulo_basico', 'pagina_origen'
        ]
        
        # Asegurar que todas las columnas existan
        for col in columnas_ordenadas:
            if col not in df.columns:
                df[col] = 'N/A'
        
        df = df[columnas_ordenadas]
        
        # Guardar en Excel con formato especial para MPN
        archivo_excel = f"resultados/{nombre_base}.xlsx"
        with pd.ExcelWriter(archivo_excel, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Productos')
            
            # Obtener la hoja de trabajo para formatear
            worksheet = writer.sheets['Productos']
            
            # Formatear columna MPN como texto para evitar notación científica
            if 'mpn' in df.columns:
                mpn_col_idx = df.columns.get_loc('mpn') + 1  # +1 porque Excel usa índices basados en 1
                for row in range(2, len(df) + 2):  # Empezar desde fila 2 (después del encabezado)
                    cell = worksheet.cell(row=row, column=mpn_col_idx)
                    if cell.value and cell.value != 'N/A':
                        # Formatear como texto sin prefijo de comilla
                        cell.number_format = '@'  # Formato de texto
                        cell.value = str(cell.value)
        
        logger.info(f"Resultados guardados en Excel: {archivo_excel}")
        
        # Guardar en JSON con codificación UTF-8
        archivo_json = f"resultados/{nombre_base}.json"
        with open(archivo_json, 'w', encoding='utf-8') as f:
            json.dump(productos, f, ensure_ascii=False, indent=2)
        logger.info(f"Resultados guardados en JSON: {archivo_json}")
        
        # Guardar en CSV con codificación UTF-8 y BOM para Excel
        archivo_csv = f"resultados/{nombre_base}.csv"
        df.to_csv(archivo_csv, index=False, encoding='utf-8-sig')
        logger.info(f"Resultados guardados en CSV: {archivo_csv}")
        
        return archivo_excel

def main():
    import sys
    
    if len(sys.argv) != 2:
        print("Uso: python extraer_categoria.py <URL_CATEGORIA>")
        print("Ejemplo: python extraer_categoria.py https://www.nafarrate.com/categoria-producto/diagnostico-fisico")
        sys.exit(1)
    
    url_categoria = sys.argv[1]
    
    # Extraer nombre de categoría de la URL y limpiar caracteres especiales
    nombre_categoria = url_categoria.split('/')[-1] if url_categoria.endswith('/') else url_categoria.split('/')[-1]
    
    # Limpiar caracteres especiales del nombre de archivo
    nombre_categoria = re.sub(r'[?&;=:]', '', nombre_categoria)  # Eliminar caracteres de URL
    nombre_categoria = re.sub(r'[<>:"/\|*]', '', nombre_categoria)  # Eliminar caracteres no válidos para archivos
    nombre_categoria = nombre_categoria.replace(' ', '-')  # Reemplazar espacios con guiones
    
    # Si queda vacío después de la limpieza, usar un nombre por defecto
    if not nombre_categoria:
        nombre_categoria = "categoria-productos"
    
    scraper = CategoriaScraper()
    
    print(f"\n🔍 Extrayendo productos de: {url_categoria}")
    print("="*60)
    
    # Paso 1: Extraer URLs de productos
    productos_urls = scraper.extraer_productos_categoria(url_categoria)
    
    if not productos_urls:
        print("❌ No se encontraron productos en esta categoría")
        return
    
    print(f"\n✅ Encontrados {len(productos_urls)} productos")
    print("\n🔄 Extrayendo datos detallados...")
    
    # Paso 2: Extraer datos detallados
    productos_detallados = []
    
    for i, producto_url in enumerate(productos_urls, 1):
        print(f"\rProcesando producto {i}/{len(productos_urls)}", end="", flush=True)
        
        datos = scraper.extraer_datos_producto(producto_url['url'])
        if datos:
            # Agregar datos básicos
            datos['titulo_basico'] = producto_url['titulo_basico']
            datos['pagina_origen'] = producto_url['pagina_origen']
            productos_detallados.append(datos)
        
        # Pausa entre productos
        time.sleep(0.5)
    
    print(f"\n\n✅ Extracción completada: {len(productos_detallados)} productos procesados")
    
    # Paso 3: Guardar resultados
    archivo_excel = scraper.guardar_resultados(productos_detallados, nombre_categoria)
    
    # Mostrar resumen
    print("\n" + "="*60)
    print("📊 RESUMEN DE EXTRACCIÓN")
    print("="*60)
    print(f"Categoría: {nombre_categoria}")
    print(f"Productos encontrados: {len(productos_detallados)}")
    print(f"Archivo principal: {archivo_excel}")
    
    if productos_detallados:
        print("\n🔝 PRIMEROS 5 PRODUCTOS:")
        print("-" * 50)
        for i, producto in enumerate(productos_detallados[:5], 1):
            titulo = producto.get('titulo', 'N/A')[:50]
            precio = producto.get('precio', 'N/A')
            print(f"{i}. {titulo}... - Precio: {precio}")
    
    print("\n🎉 ¡Extracción completada exitosamente!")

if __name__ == "__main__":
    main()