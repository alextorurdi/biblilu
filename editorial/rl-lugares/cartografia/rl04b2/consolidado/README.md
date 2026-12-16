# RL-04b.2d.15 — candidato V3 corregido

Sin publicación. El generador exige los cuatro GeoJSON originales y las seis teselas ETOPO especificadas en manifest.json. No descarga archivos. No sobrescribe fuentes. Ejecutar con un directorio de salida separado y vacío.

```sh
python -m pip install -r requirements.txt
python generar.py --etopo /ruta/cache-etopo --geojson /ruta/geojson-originales --out /ruta/salida-v3
```

Entorno de referencia: Python 3.13.5, GEOS 3.13.1, GDAL 3.12.1, PROJ 9.7.1, libwebp 1.6.0, libavif 1.4.2, zlib 1.3.1. Las dependencias directas están fijadas; no es un lock de todo el entorno ni una certificación multiplataforma. El proceso falla si las huellas esperadas no coinciden. El generador reproduce los doce gráficos PNG/WebP de V3 y el GeoJSON terrestre reparado; AVIF es una prueba de optimización adicional, aún no aprobada como política general. AVIF Q85, 4:4:4, speed 6 en Pillow.

Fuentes y derechos: Natural Earth v5.1.2, dominio público (https://www.naturalearthdata.com/about/terms-of-use/; copia de licencia en LICENSE-Natural-Earth.md del directorio superior del repositorio); NOAA ETOPO 2022 v1, 15 segundos, surface elevation, CC0 1.0 (https://www.ncei.noaa.gov/products/etopo-global-relief-model). La matriz se aplica solo al perfil de orientación histórica: relieve contemporáneo, sin reconstrucción paleogeográfica. Los ejes auxiliares no son cauces antiguos comprobados. Los recortes de alta resolución no intervienen en esta reproducción.

Mantener los GeoTIFF maestros fuera de Git ordinario y conservar sus copias verificadas. El paquete no contiene los GeoTIFF. Los cuatro GeoJSON y el derivado reparado están en la rama revision-lugares. Las imágenes se mantienen localmente hasta su incorporación y aprobación de publicación. No modifica la web pública.

## Actualización del 16 de diciembre de 2026 · RL-04b.2

El acta de 16e recoge la aprobación de AVIF Q85 y de WebP sin pérdida. Sustituye el carácter provisional descrito en la nota histórica de 15. El candidato servido en la rama de revisión es `docs/apendices/cartografia-detalle/visor-v3-candidato.html`. La copia de laboratorio y el visor público conservan su versión anterior.

Los tres WebP de referencia permiten reconstruir sin pérdida el RGB original. Los AVIF a tamaño completo deben reproducir las tres huellas de `optimizar_avif.py`. Los niveles menores se calculan directamente a partir del tamaño mayor. La distribución se verifica con Pillow 13.0.0, libavif 1.4.2 y libwebp 1.6.0. El entorno de generación del relieve figura arriba.

Desde la raíz, en una carpeta de salida nueva, se pueden ejecutar estos controles. Los dos últimos requieren Playwright y Chromium.

```sh
python scripts/check_rl04_masters.py /ruta/RL-04b2-maestros.zip
python scripts/build_rl04_variants.py --out build/rl04/variantes --check
python scripts/check_rl04_backgrounds.py --http-only
python scripts/check_rl04_backgrounds.py
python scripts/check_rl04_viewer.py
```

El control de los maestros solo lee el paquete de custodia. Los tres recortes de detalle muestran WGS 84 horizontal en los GeoTIFF. La cabecera comprimida alude a NASADEM, pero falta la acreditación del producto y de la referencia vertical. Quedan fuera de la generación V3. Las variantes de distribución conservan la misma extensión y solo reducen datos para pantallas pequeñas. El zoom nunca aporta una resolución nativa superior a la original.
