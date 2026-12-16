# RL-04b.2d.15 — candidato V3 corregido

Sin publicación. El generador exige los cuatro GeoJSON originales y las seis teselas ETOPO especificadas en manifest.json. No descarga archivos. No sobrescribe fuentes. Ejecutar con un directorio de salida separado y vacío.

```sh
python -m pip install -r requirements.txt
python generar.py --etopo /ruta/cache-etopo --geojson /ruta/geojson-originales --out /ruta/salida-v3
```

Entorno de referencia: Python 3.13.5, GEOS 3.13.1, GDAL 3.12.1, PROJ 9.7.1, libwebp 1.6.0, libavif 1.4.2, zlib 1.3.1. Las dependencias directas están fijadas; no es un lock de todo el entorno ni una certificación multiplataforma. El proceso falla si las huellas esperadas no coinciden. El generador reproduce los doce gráficos PNG/WebP de V3 y el GeoJSON terrestre reparado; AVIF es una prueba de optimización adicional, aún no aprobada como política general. AVIF Q85, 4:4:4, speed 6 en Pillow.

Fuentes y derechos: Natural Earth v5.1.2, dominio público (https://www.naturalearthdata.com/about/terms-of-use/; copia de licencia en LICENSE-Natural-Earth.md del directorio superior del repositorio); NOAA ETOPO 2022 v1, 15 segundos, surface elevation, CC0 1.0 (https://www.ncei.noaa.gov/products/etopo-global-relief-model). La matriz se aplica solo al perfil de orientación histórica: relieve contemporáneo, sin reconstrucción paleogeográfica. Los ejes auxiliares no son cauces antiguos comprobados. Los recortes de alta resolución no intervienen en esta reproducción.

Mantener los GeoTIFF maestros fuera de Git ordinario y conservar sus copias verificadas. El paquete no contiene los GeoTIFF. Los cuatro GeoJSON y el derivado reparado están en la rama revision-lugares. Las imágenes se mantienen localmente hasta su incorporación y aprobación de publicación. No modifica la web pública.
