# Scraper de Productos Nafarrate.com

Sistema completo de extracción de datos de productos desde nafarrate.com con exportación automática a Excel.

## 🚀 Características

- **Extracción completa de datos**: Precio, nombre, código, marca, MPN, disponibilidad, categoría
- **Múltiples modos de operación**: Producto individual, categoría, marca, o extracción masiva
- **Exportación automática**: Excel, JSON y CSV
- **Manejo de errores robusto**: Reintentos automáticos y logging detallado
- **Progreso guardado**: Continúa desde donde se quedó en caso de interrupción
- **Interfaz amigable**: Modo interactivo y línea de comandos
- **Concurrencia controlada**: Extracción rápida sin sobrecargar el servidor

## 📋 Requisitos

- Python 3.7+
- Conexión a internet
- Espacio en disco para resultados

## 🛠️ Instalación

1. **Clonar o descargar los archivos** en una carpeta (ej: `d:\scraping`)

2. **Crear entorno virtual** (recomendado):
   ```bash
   python -m venv venv
   ```

3. **Activar entorno virtual**:
   
   **En Windows:**
   ```bash
   venv\Scripts\activate
   ```
   
   **O usar el archivo batch:**
   ```bash
   activar_entorno.bat
   ```
   
   **En Linux/Mac:**
   ```bash
   source venv/bin/activate
   ```

4. **Instalar dependencias**:
   ```bash
   pip install -r requirements.txt
   ```

5. **Verificar instalación**:
   ```bash
   python main.py --help
   ```

> **💡 Importante**: Siempre activa el entorno virtual antes de usar el scraper. Verás `(venv)` al inicio de tu línea de comandos cuando esté activo.

## 📁 Estructura del Proyecto

```
scraping/
├── main.py                 # Script principal con interfaz
├── product_scraper.py      # Scraper básico
├── advanced_scraper.py     # Scraper avanzado con Selenium
├── mass_scraper.py         # Scraper masivo con concurrencia
├── ejemplo_uso.py          # Ejemplos prácticos de uso
├── requirements.txt        # Dependencias
├── activar_entorno.bat     # Script para activar entorno virtual (Windows)
├── config.json            # Configuración (se crea automáticamente)
├── README.md              # Este archivo
├── venv/                  # Entorno virtual (se crea con python -m venv venv)
└── resultados/            # Carpeta de resultados (se crea automáticamente)
    ├── *.xlsx             # Archivos Excel
    ├── *.json             # Archivos JSON
    ├── *.csv              # Archivos CSV
    └── progreso_*.json    # Archivos de progreso
```

## 🎯 Uso Rápido

### Modo Interactivo (Recomendado)
```bash
python main.py --interactive
```

### Línea de Comandos

**Producto individual:**
```bash
python main.py --url "https://www.nafarrate.com/producto/ejemplo/"
```

**Categoría completa:**
```bash
python main.py --category "https://www.nafarrate.com/categoria/diagnostico-fisico/"
```

**Marca específica:**
```bash
python main.py --brand "welch-allyn"
```

**Extracción masiva:**
```bash
python main.py --mass --max-products 100
```

## ⚙️ Configuración

El archivo `config.json` se crea automáticamente con valores por defecto. Puedes modificarlo:

```json
{
  "base_url": "https://www.nafarrate.com",
  "max_workers": 3,
  "delay_between_requests": 0.5,
  "max_retries": 3,
  "timeout": 10,
  "use_selenium": false,
  "headless_browser": true,
  "max_products_per_category": 500,
  "max_pages_per_category": 20,
  "save_images": false,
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
```

### Parámetros Importantes:

- **max_workers**: Número de hilos concurrentes (recomendado: 2-5)
- **delay_between_requests**: Pausa entre solicitudes en segundos
- **use_selenium**: Usar navegador para sitios con JavaScript
- **max_products_per_category**: Límite de productos por categoría
- **output_formats**: Formatos de salida ["excel", "json", "csv"]

## 📊 Datos Extraídos

Cada producto incluye:

| Campo | Descripción | Ejemplo |
|-------|-------------|----------|
| titulo | Nombre del producto | "Tensiómetro Digital" |
| precio | Precio en euros | "125.50" |
| marca | Marca del producto | "WELCH ALLYN" |
| mpn | Número de parte del fabricante | "00732094201741" |
| codigo | Código interno | "WA97200-CL" |
| disponibilidad | Estado de stock | "En stock" |
| categoria | Categoría del producto | "Diagnóstico Físico" |
| url | URL del producto | "https://..." |
| imagenes | URLs de imágenes | ["url1", "url2"] |
| fecha_extraccion | Timestamp | "2024-01-15 10:30:00" |

## 📈 Formatos de Salida

### Excel (.xlsx)
- **Hoja "Productos"**: Todos los datos
- **Hoja "Estadísticas"**: Resumen y métricas
- **Columnas autoajustadas** para mejor visualización

### JSON (.json)
- Formato estructurado para integración con APIs
- Codificación UTF-8 para caracteres especiales

### CSV (.csv)
- Compatible con Excel y otras herramientas
- Codificación UTF-8 con BOM

## 🔄 Continuación de Procesos

El sistema guarda automáticamente el progreso:

- **Archivos de progreso**: `progreso_*.json`
- **Recuperación automática**: Continúa desde la última posición
- **Manejo de interrupciones**: Ctrl+C guarda el progreso actual

## 🚨 Manejo de Errores

- **Reintentos automáticos**: Hasta 3 intentos por producto
- **Logging detallado**: Archivo de log con todos los eventos
- **Timeouts configurables**: Evita bloqueos indefinidos
- **Validación de datos**: Verifica la calidad de los datos extraídos

## 📝 Ejemplos de Uso

### 1. Extracción de una marca específica
```bash
# Extraer todos los productos de Welch Allyn
python main.py --brand "welch-allyn" --max-products 50
```

### 2. Monitoreo de precios de una categoría
```bash
# Extraer productos de diagnóstico físico
python main.py --category "https://www.nafarrate.com/categoria/diagnostico-fisico/"
```

### 3. Verificación de un producto específico
```bash
# Verificar datos de un producto
python main.py --url "https://www.nafarrate.com/producto/tensiometro-digital-omron-m3/"
```

### 4. Extracción masiva programada
```bash
# Extracción completa con límites
python main.py --mass --max-products 200
```

## 🔧 Solución de Problemas

### Error de conexión
- Verificar conexión a internet
- Aumentar timeout en configuración
- Reducir max_workers

### Datos incompletos
- Activar use_selenium en config.json
- Aumentar delay_between_requests
- Verificar que la URL sea correcta

### Proceso lento
- Aumentar max_workers (máximo 5)
- Reducir delay_between_requests
- Limitar max_products_per_category

### Archivos no se crean
- Verificar permisos de escritura
- Comprobar espacio en disco
- Revisar logs para errores específicos

## 📋 Casos de Uso Comunes

### 1. Actualización de Catálogo
```bash
# Extracción diaria de productos nuevos
python main.py --mass --max-products 100
```

### 2. Monitoreo de Precios
```bash
# Verificar precios de marcas específicas
python main.py --brand "omron"
python main.py --brand "welch-allyn"
```

### 3. Análisis de Competencia
```bash
# Extraer categorías específicas
python main.py --category "https://www.nafarrate.com/categoria/especialidades/"
```

### 4. Importación a Sistema Propio
- Usar archivos CSV para importación directa
- JSON para integración con APIs
- Excel para revisión manual

## 🔒 Consideraciones Éticas

- **Respeta los términos de servicio** del sitio web
- **No sobrecargues el servidor** (usa delays apropiados)
- **Usa los datos responsablemente** (solo para uso comercial legítimo)
- **Mantén la configuración conservadora** por defecto

## 🆘 Soporte

Para problemas o mejoras:

1. Revisar los logs en la consola
2. Verificar la configuración en `config.json`
3. Comprobar los archivos de progreso en `resultados/`
4. Probar con un producto individual primero

## 📄 Licencia

Este proyecto es para uso educativo y comercial legítimo. Asegúrate de cumplir con los términos de servicio del sitio web objetivo.

---

**¡Listo para extraer datos de productos de manera eficiente y profesional!** 🎉