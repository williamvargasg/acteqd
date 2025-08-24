#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para recuperar y procesar datos del scraping interrumpido
"""

import json
import os
import pandas as pd
from datetime import datetime
import logging
from mass_scraper import MassProductScraper

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def recuperar_datos_progreso():
    """Recupera datos de los archivos de progreso existentes"""
    scraper = MassProductScraper()
    
    # Buscar todos los archivos de progreso
    archivos_progreso = []
    for archivo in os.listdir('.'):
        if archivo.startswith('progreso_categorias_') and archivo.endswith('.json'):
            archivos_progreso.append(archivo)
    
    archivos_progreso.sort(key=lambda x: int(x.split('_')[2].split('.')[0]))
    logger.info(f"Encontrados {len(archivos_progreso)} archivos de progreso")
    
    # Cargar el último archivo de progreso
    if archivos_progreso:
        ultimo_archivo = archivos_progreso[-1]
        logger.info(f"Cargando último progreso: {ultimo_archivo}")
        scraper.load_progress(ultimo_archivo)
    
    return scraper, archivos_progreso

def generar_reporte_progreso(archivos_progreso):
    """Genera un reporte del progreso del scraping"""
    reporte = {
        'total_archivos': len(archivos_progreso),
        'ultimo_archivo': archivos_progreso[-1] if archivos_progreso else 'N/A',
        'categorias_procesadas': 0,
        'productos_encontrados': 0
    }
    
    if archivos_progreso:
        # Extraer número de categorías del último archivo
        ultimo_numero = int(archivos_progreso[-1].split('_')[2].split('.')[0])
        reporte['categorias_procesadas'] = ultimo_numero
    
    return reporte

def crear_excel_desde_logs():
    """Crea un archivo Excel con información extraída de los logs"""
    logger.info("Analizando logs para extraer información...")
    
    categorias_info = []
    
    try:
        # Intentar diferentes codificaciones
        encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
        lineas = []
        
        for encoding in encodings:
            try:
                with open('scraper.log', 'r', encoding=encoding) as f:
                    lineas = f.readlines()
                logger.info(f"Archivo leído exitosamente con codificación: {encoding}")
                break
            except UnicodeDecodeError:
                continue
        
        if not lineas:
            logger.error("No se pudo leer el archivo con ninguna codificación")
            return None
        
        categoria_actual = None
        productos_categoria = 0
        
        for linea in lineas:
            if 'Procesando categoría' in linea:
                # Extraer información de la categoría
                partes = linea.split(': ')
                if len(partes) >= 2:
                    info_categoria = partes[1].strip()
                    categoria_actual = info_categoria
                    productos_categoria = 0
            
            elif 'Categoría completada:' in linea and categoria_actual:
                # Extraer número de productos
                partes = linea.split(': ')
                if len(partes) >= 2:
                    productos_str = partes[1].strip().split(' ')[0]
                    try:
                        productos_categoria = int(productos_str)
                    except ValueError:
                        productos_categoria = 0
                
                categorias_info.append({
                    'categoria': categoria_actual,
                    'productos_encontrados': productos_categoria,
                    'estado': 'Completada'
                })
                
                categoria_actual = None
    
    except FileNotFoundError:
        logger.error("No se encontró el archivo scraper.log")
        return None
    
    if categorias_info:
        # Crear DataFrame
        df = pd.DataFrame(categorias_info)
        
        # Crear archivo Excel
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"resultados/resumen_scraping_{timestamp}.xlsx"
        
        # Asegurar que existe el directorio
        os.makedirs('resultados', exist_ok=True)
        
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            # Hoja principal con categorías
            df.to_excel(writer, sheet_name='Categorias_Procesadas', index=False)
            
            # Hoja de estadísticas
            stats = {
                'Total_Categorias_Procesadas': len(df),
                'Total_Productos_Encontrados': df['productos_encontrados'].sum(),
                'Promedio_Productos_por_Categoria': df['productos_encontrados'].mean(),
                'Categoria_con_Mas_Productos': df.loc[df['productos_encontrados'].idxmax(), 'categoria'] if not df.empty else 'N/A',
                'Max_Productos_en_Categoria': df['productos_encontrados'].max() if not df.empty else 0
            }
            
            stats_df = pd.DataFrame(list(stats.items()), columns=['Metrica', 'Valor'])
            stats_df.to_excel(writer, sheet_name='Estadisticas', index=False)
        
        logger.info(f"Archivo Excel creado: {filename}")
        logger.info(f"Categorías procesadas: {len(df)}")
        logger.info(f"Total productos encontrados: {df['productos_encontrados'].sum()}")
        
        return filename
    
    return None

def main():
    logger.info("=== RECUPERACIÓN DE DATOS DEL SCRAPING ===")
    
    # Recuperar datos de progreso
    scraper, archivos_progreso = recuperar_datos_progreso()
    
    # Generar reporte
    reporte = generar_reporte_progreso(archivos_progreso)
    logger.info(f"Reporte de progreso: {reporte}")
    
    # Crear Excel desde logs
    archivo_excel = crear_excel_desde_logs()
    
    if archivo_excel:
        logger.info(f"✅ Datos recuperados exitosamente en: {archivo_excel}")
    else:
        logger.warning("⚠️ No se pudieron recuperar datos suficientes")
    
    # Mostrar resumen
    logger.info("=== RESUMEN ===")
    logger.info(f"Archivos de progreso encontrados: {len(archivos_progreso)}")
    logger.info(f"Categorías procesadas: {reporte['categorias_procesadas']}")
    logger.info("El scraping se interrumpió antes de extraer datos detallados de productos")
    logger.info("Se ha creado un resumen basado en los logs disponibles")

if __name__ == "__main__":
    main()