# Comparative Analysis

Esta carpeta contiene los scripts para construir una comparacion entre implementaciones a partir de las metricas exportadas por SonarQube Cloud.

El objetivo de este flujo es:

- leer las metricas crudas guardadas en `../metrics/`
- construir una matriz booleana de presencia de metricas
- generar una tabla Excel mas legible para inspeccion manual

## Estructura

- [metric_definitions.py](/home/javier/Documents/HDTNProject/sqc/tools_sqc/comparative_analysis/metric_definitions.py)
- [build_metrics_presence_matrix.py](/home/javier/Documents/HDTNProject/sqc/tools_sqc/comparative_analysis/build_metrics_presence_matrix.py)
- [build_metrics_presence_excel.py](/home/javier/Documents/HDTNProject/sqc/tools_sqc/comparative_analysis/build_metrics_presence_excel.py)
- [output](/home/javier/Documents/HDTNProject/sqc/tools_sqc/comparative_analysis/output)

## Orden de ejecucion

Los scripts se ejecutan en este orden:

1. `build_metrics_presence_matrix.py`
2. `build_metrics_presence_excel.py`

El segundo depende de la salida generada por el primero.

## Script 1: build_metrics_presence_matrix.py

Este script lee cada `project_measures.csv` ubicado en las subcarpetas de `../metrics/` y construye una matriz booleana comparativa.

### Que hace

- recorre las implementaciones presentes en `../metrics/`
- busca `project_measures.csv` en cada implementacion
- compara las metricas definidas en las secciones `1.1` a `1.11`
- marca `true` si una metrica existe y su campo `value` no esta vacio
- marca `false` si la metrica no existe o esta vacia

### Archivos que genera

Por defecto genera estos archivos dentro de [output](/home/javier/Documents/HDTNProject/sqc/tools_sqc/comparative_analysis/output):

- [metrics_presence_matrix.csv](/home/javier/Documents/HDTNProject/sqc/tools_sqc/comparative_analysis/output/metrics_presence_matrix.csv)
- [metrics_presence_matrix.md](/home/javier/Documents/HDTNProject/sqc/tools_sqc/comparative_analysis/output/metrics_presence_matrix.md)

### Como ejecutarlo

Desde `tools_sqc/`:

```bash
python3 comparative_analysis/build_metrics_presence_matrix.py
```

### Parametros opcionales

```bash
python3 comparative_analysis/build_metrics_presence_matrix.py \
  --metrics-dir "metrics" \
  --output-csv "comparative_analysis/output/metrics_presence_matrix.csv" \
  --output-md "comparative_analysis/output/metrics_presence_matrix.md"
```

## Script 2: build_metrics_presence_excel.py

Este script toma el CSV consolidado generado en el paso anterior y crea una version Excel con formato visual.

### Que hace

- lee `metrics_presence_matrix.csv`
- genera un archivo `.xlsx`
- aplica formato para facilitar la lectura

### Formato aplicado

- encabezados coloreados
- agrupacion visual por seccion
- celdas fusionadas para la categoria
- colores para `true` y `false`
- autofiltro
- congelado de paneles
- anchos de columna ajustados

### Archivo que genera

Por defecto genera:

- [metrics_presence_matrix.xlsx](/home/javier/Documents/HDTNProject/sqc/tools_sqc/comparative_analysis/output/metrics_presence_matrix.xlsx)

### Como ejecutarlo

Desde `tools_sqc/`:

```bash
python3 comparative_analysis/build_metrics_presence_excel.py
```

### Parametros opcionales

```bash
python3 comparative_analysis/build_metrics_presence_excel.py \
  --input-csv "comparative_analysis/output/metrics_presence_matrix.csv" \
  --output-xlsx "comparative_analysis/output/metrics_presence_matrix.xlsx"
```

## Archivo auxiliar: metric_definitions.py

Este archivo no se ejecuta directamente.

Contiene:

- la definicion centralizada de las secciones `1.1` a `1.11`
- la lista de metricas esperadas por seccion
- las rutas por defecto usadas por los scripts

Separar estas definiciones evita duplicar la configuracion entre scripts.

## Flujo completo

Si queres correr todo el proceso manualmente:

```bash
python3 comparative_analysis/build_metrics_presence_matrix.py
python3 comparative_analysis/build_metrics_presence_excel.py
```

## Requisitos

- Python 3
- `pandas`
- `openpyxl`

Si queres validar si estan instalados:

```bash
python3 -c "import pandas, openpyxl; print('ok')"
```

## Entradas y salidas

### Entrada esperada

La entrada principal del flujo es:

- `../metrics/<implementacion>/project_measures.csv`

### Salidas del flujo

Las salidas derivadas se guardan en `comparative_analysis/output/`:

- `metrics_presence_matrix.csv`
- `metrics_presence_matrix.md`
- `metrics_presence_matrix.xlsx`

La idea es mantener `../metrics/` solo para las metricas crudas exportadas desde SonarQube.
