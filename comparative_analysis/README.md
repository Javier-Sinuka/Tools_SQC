# Comparative Analysis

Esta carpeta contiene el generador de matrices comparativas a partir de las metricas exportadas por SonarQube Cloud.

El flujo toma como entrada los archivos:

- `../metrics/<implementacion>/project_measures.csv`

Y puede generar:

- una matriz booleana de presencia de metricas
- una matriz con los valores medidos de cada metrica
- salidas en `CSV`, `Markdown` y `Excel`

## Estructura

- [build_metrics_matrix.py](/home/javier/Documents/HDTNProject/sqc/tools_sqc/comparative_analysis/build_metrics_matrix.py): script principal para generar matrices.
- [metric_definitions.py](/home/javier/Documents/HDTNProject/sqc/tools_sqc/comparative_analysis/metric_definitions.py): definicion centralizada de secciones y metricas.
- [excel_formatting.py](/home/javier/Documents/HDTNProject/sqc/tools_sqc/comparative_analysis/excel_formatting.py): formato comun para los archivos Excel.
- [output](/home/javier/Documents/HDTNProject/sqc/tools_sqc/comparative_analysis/output): carpeta por defecto para archivos generados.

## Script Principal

El script principal es:

```bash
python3 comparative_analysis/build_metrics_matrix.py
```

Si se ejecuta sin parametros, genera ambas matrices en todos los formatos disponibles:

- `CSV`
- `Markdown`
- `XLSX`

## Parametros

### `--matrix-type`

Selecciona que tipo de matriz generar.

Valores posibles:

- `boolean`: genera la matriz de presencia.
- `value`: genera la matriz de valores.
- `both`: genera ambas matrices. Es el valor por defecto.

Ejemplos:

```bash
python3 comparative_analysis/build_metrics_matrix.py --matrix-type boolean
python3 comparative_analysis/build_metrics_matrix.py --matrix-type value
python3 comparative_analysis/build_metrics_matrix.py --matrix-type both
```

### `--formats`

Selecciona que formatos generar.

Valores posibles:

- `csv`
- `md`
- `xlsx`
- `all`

Ejemplos:

```bash
python3 comparative_analysis/build_metrics_matrix.py --formats csv
python3 comparative_analysis/build_metrics_matrix.py --formats csv md
python3 comparative_analysis/build_metrics_matrix.py --formats xlsx
python3 comparative_analysis/build_metrics_matrix.py --formats all
```

### `--metrics-dir`

Indica donde estan las metricas crudas exportadas desde SonarQube.

Por defecto usa:

```text
metrics/
```

Ejemplo:

```bash
python3 comparative_analysis/build_metrics_matrix.py \
  --metrics-dir "metrics"
```

### `--output-dir`

Indica el directorio base donde guardar los archivos generados.

Por defecto usa:

```text
comparative_analysis/output/
```

Dentro de ese directorio, el script crea subcarpetas segun el tipo de matriz:

- `boolean_matrix/`
- `value_matrix/`

Ejemplo:

```bash
python3 comparative_analysis/build_metrics_matrix.py \
  --output-dir "comparative_analysis/output"
```

Tambien podes enviar las salidas a otra ubicacion:

```bash
python3 comparative_analysis/build_metrics_matrix.py \
  --matrix-type value \
  --output-dir "/tmp/sqc_tables"
```

En ese caso, los archivos quedan en:

```text
/tmp/sqc_tables/value_matrix/
```

## Matriz Booleana

La matriz booleana responde:

```text
Esta implementacion tiene un valor medido para esta metrica?
```

Criterio:

- `true`: la metrica existe en `project_measures.csv` y su campo `value` no esta vacio.
- `false`: la metrica no existe o su campo `value` esta vacio.

Ejemplo:

```csv
Javier-Sinuka_bp,,reliability,bugs,5,False
```

Para `BP / Bugs`, la matriz booleana muestra `true`, porque `value = 5`.

Comando:

```bash
python3 comparative_analysis/build_metrics_matrix.py --matrix-type boolean
```

Salidas por defecto:

- [output/boolean_matrix/metrics_presence_matrix.csv](/home/javier/Documents/HDTNProject/sqc/tools_sqc/comparative_analysis/output/boolean_matrix/metrics_presence_matrix.csv)
- [output/boolean_matrix/metrics_presence_matrix.md](/home/javier/Documents/HDTNProject/sqc/tools_sqc/comparative_analysis/output/boolean_matrix/metrics_presence_matrix.md)
- [output/boolean_matrix/metrics_presence_matrix.xlsx](/home/javier/Documents/HDTNProject/sqc/tools_sqc/comparative_analysis/output/boolean_matrix/metrics_presence_matrix.xlsx)

## Matriz De Valores

La matriz de valores responde:

```text
Que valor medido tiene esta implementacion para esta metrica?
```

Criterio:

- si la metrica existe y tiene `value`, se muestra ese valor.
- si la metrica no existe o su `value` esta vacio, la celda queda vacia.

Ejemplo:

```csv
Javier-Sinuka_bp,,reliability,bugs,5,False
```

Para `BP / Bugs`, la matriz de valores muestra `5`.

Comando:

```bash
python3 comparative_analysis/build_metrics_matrix.py --matrix-type value
```

Salidas por defecto:

- [output/value_matrix/metrics_value_matrix.csv](/home/javier/Documents/HDTNProject/sqc/tools_sqc/comparative_analysis/output/value_matrix/metrics_value_matrix.csv)
- [output/value_matrix/metrics_value_matrix.md](/home/javier/Documents/HDTNProject/sqc/tools_sqc/comparative_analysis/output/value_matrix/metrics_value_matrix.md)
- [output/value_matrix/metrics_value_matrix.xlsx](/home/javier/Documents/HDTNProject/sqc/tools_sqc/comparative_analysis/output/value_matrix/metrics_value_matrix.xlsx)

## Flujo Completo

Generar todo:

```bash
python3 comparative_analysis/build_metrics_matrix.py
```

Generar solo Excel de ambas matrices:

```bash
python3 comparative_analysis/build_metrics_matrix.py --matrix-type both --formats xlsx
```

Generar solo CSV y Markdown de valores en una carpeta custom:

```bash
python3 comparative_analysis/build_metrics_matrix.py \
  --matrix-type value \
  --formats csv md \
  --output-dir "comparative_analysis/output_custom"
```

## Formato Excel

Los archivos `.xlsx` aplican:

- encabezado azul
- columna `Section` fusionada por bloque
- columna `Metric` coloreada por seccion
- colores en celdas de datos segun presencia o ausencia de valor
- autofiltro
- paneles congelados
- anchos de columna ajustados

## Requisitos

- Python 3
- `pandas`
- `openpyxl`

Para validar dependencias:

```bash
python3 -c "import pandas, openpyxl; print('ok')"
```

## Salidas

Por defecto, las salidas derivadas se guardan en:

```text
comparative_analysis/output/boolean_matrix/
comparative_analysis/output/value_matrix/
```

La carpeta `../metrics/` queda reservada para las metricas crudas exportadas desde SonarQube.
