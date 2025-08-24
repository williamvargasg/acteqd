#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
sys.path.append('.')

import requests
from bs4 import BeautifulSoup
from extraer_categoria import CategoriaScraper

def test_solo_categoria():
    url = "https://www.nafarrate.com/producto/bateria-recargable-2-5v-color-roja"
    
    # Obtener soup
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    })
    
    response = session.get(url, timeout=10)
    soup = BeautifulSoup(response.content, 'html.parser')
    
    # Crear instancia del scraper
    scraper = CategoriaScraper()
    
    print("=== TEST SOLO CATEGORÍA ===")
    
    # Llamar directamente a la función
    categoria = scraper.extraer_categoria(soup)
    print(f"Categoría retornada: '{categoria}'")
    
    # También probar el título para comparar
    titulo = scraper.extraer_titulo(soup)
    print(f"Título retornado: '{titulo}'")
    
    # Verificar si son iguales
    print(f"¿Son iguales?: {categoria == titulo}")

if __name__ == "__main__":
    test_solo_categoria()