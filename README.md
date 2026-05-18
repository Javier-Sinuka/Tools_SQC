# Exportador de metricas de SonarQube Cloud

Este proyecto contiene el script [export_sonar_metrics.py](/home/javier/Documents/HDTNProject/sqc/tools_sqc/export_sonar_metrics.py), cuya funcion es descargar metricas de un proyecto de SonarQube Cloud y exportarlas a archivos `JSON` y `CSV`.

El analisis comparativo derivado se agrupo en la carpeta [comparative_analysis](/home/javier/Documents/HDTNProject/sqc/tools_sqc/comparative_analysis), para dejar `metrics/` reservado unicamente a las exportaciones crudas de SonarQube.

## Que descarga

El script consulta la API de SonarQube Cloud y exporta:

- Catalogo de metricas disponibles.
- Metricas globales del proyecto.
- Metricas por archivo.
- Metricas por directorio.
- Historial de metricas.
- Issues detallados.
- Estado del Quality Gate.
- Un resumen final de la exportacion.

## Requisitos

- Python 3.
- Un token valido de SonarQube Cloud.
- Acceso al proyecto en SonarQube Cloud que queres consultar.

## Como ejecutar

Primero exporta el token:

```bash
export SONAR_TOKEN="tu_token"
```

### `--project-key`

Indica el `project key` del proyecto en SonarQube Cloud.

Si no se pasa, usa el valor por defecto definido en el script o en la variable de entorno `SONAR_PROJECT_KEY`.

Ejemplo:

```bash
python3 export_sonar_metrics.py --project-key "TU_PROJECT_KEY"
```

### `--output-dir`

Indica donde guardar las metricas exportadas.

Si la ruta es relativa, se interpreta desde el directorio donde esta el script. Si la carpeta no existe, el script la crea automaticamente.

Ejemplo:

```bash
python3 export_sonar_metrics.py --output-dir "metrics/otra_carpeta/"
```

En ese caso los archivos se guardaran en:

```text
sqc/tools_sqc/metrics/ion/
```

### `--branch`

Permite consultar una rama especifica del proyecto.

Si no se pasa, el script consulta la rama principal del proyecto en SonarQube Cloud. Si definis la variable de entorno `SONAR_BRANCH`, ese valor se usa como default.

Ejemplo:

```bash
python3 export_sonar_metrics.py --branch "integration"
```

### `--base-url`

Permite cambiar la URL base del servidor de SonarQube. Por defecto apunta a SonarQube Cloud:

```text
https://sonarcloud.io
```

Normalmente no hace falta cambiarlo salvo que quieras reutilizar el script contra otra instancia compatible.

Ejemplo:

```bash
python3 export_sonar_metrics.py --base-url "https://sonarcloud.io"
```

### `--token`

Permite pasar el token directamente por parametro en lugar de usar la variable de entorno `SONAR_TOKEN`.

Ejemplo:

```bash
python3 export_sonar_metrics.py --token "tu_token"
```

### `--force`

Si el directorio de salida ya contiene archivos, el script normalmente pide confirmacion antes de sobrescribirlos. Con `--force`, esa confirmacion se omite.

Ejemplo:

```bash
python3 export_sonar_metrics.py --output-dir "metrics/otra_carpeta/" --force
```

## Analisis comparativo

La carpeta [comparative_analysis](/home/javier/Documents/HDTNProject/sqc/tools_sqc/comparative_analysis) contiene:

- [build_metrics_matrix.py](/home/javier/Documents/HDTNProject/sqc/tools_sqc/comparative_analysis/build_metrics_matrix.py): genera matrices booleanas, matrices de valores y sus salidas `CSV`, `Markdown` o `Excel`.
- [metric_definitions.py](/home/javier/Documents/HDTNProject/sqc/tools_sqc/comparative_analysis/metric_definitions.py): definicion centralizada de las secciones y metricas 1.1 a 1.11.
- [excel_formatting.py](/home/javier/Documents/HDTNProject/sqc/tools_sqc/comparative_analysis/excel_formatting.py): formato comun para los archivos Excel.

### Matriz booleana

Para construir la tabla booleana entre implementaciones a partir de los CSV ya descargados en `metrics/`:

```bash
python3 comparative_analysis/build_metrics_matrix.py --matrix-type boolean
```

Por defecto genera:

- `comparative_analysis/output/boolean_matrix/metrics_presence_matrix.csv`
- `comparative_analysis/output/boolean_matrix/metrics_presence_matrix.md`
- `comparative_analysis/output/boolean_matrix/metrics_presence_matrix.xlsx`

Se marca `true` cuando una metrica existe en `project_measures.csv` y su `value` no esta vacio. Si la metrica no fue exportada o aparece sin valor, se marca `false`.

Tambien se pueden cambiar las rutas:

```bash
python3 comparative_analysis/build_metrics_matrix.py \
  --matrix-type boolean \
  --metrics-dir "metrics" \
  --output-dir "comparative_analysis/output"
```

### Matriz de valores

Para construir la misma tabla, pero mostrando el valor de cada metrica:

```bash
python3 comparative_analysis/build_metrics_matrix.py --matrix-type value
```

Por defecto genera:

- `comparative_analysis/output/value_matrix/metrics_value_matrix.csv`
- `comparative_analysis/output/value_matrix/metrics_value_matrix.md`
- `comparative_analysis/output/value_matrix/metrics_value_matrix.xlsx`

Si una metrica existe y tiene `value`, la celda muestra ese valor. Por ejemplo, si `BP` tiene `bugs = 5`, la celda `Bugs / BP` queda con `5`. Si la metrica no existe o su `value` esta vacio, la celda queda vacia.

### Ejecucion completa

Para generar ambas matrices en `CSV`, `Markdown` y `Excel`:

```bash
python3 comparative_analysis/build_metrics_matrix.py
```

Tambien se puede limitar el formato de salida:

```bash
python3 comparative_analysis/build_metrics_matrix.py --matrix-type both --formats xlsx
```

### Formato Excel

Los Excel se arman sobre los CSV consolidados y aplican:

- agrupacion visual por `Section`
- formato de encabezados
- colores para presencia o ausencia de valor
- celdas congeladas
- autofiltro
- anchos de columna ajustados

## Ejemplos completos

Exportar metricas de un proyecto especifico a una subcarpeta nueva:

```bash
export SONAR_TOKEN="tu_token"
python3 export_sonar_metrics.py \
  --project-key "TU_PROJECT_KEY" \
  --output-dir "metrics/otra_carpeta/"
```

Exportar metricas de una rama especifica y sobrescribir sin confirmacion:

```bash
export SONAR_TOKEN="tu_token"
python3 export_sonar_metrics.py \
  --project-key "TU_PROJECT_KEY" \
  --branch "integration" \
  --output-dir "metrics/otra_carpeta/" \
  --force
```

## Archivos generados

La exportacion genera archivos como estos dentro del directorio indicado en `--output-dir`:

- `metrics_catalog.json`
- `metrics_catalog.csv`
- `project_measures.json`
- `project_measures.csv`
- `files_measures.json`
- `files_measures_long.csv`
- `files_measures_wide.csv`
- `directories_measures.json`
- `directories_measures_long.csv`
- `directories_measures_wide.csv`
- `history.json`
- `history.csv`
- `issues.json`
- `issues.csv`
- `quality_gate.json`
- `quality_gate.csv`
- `export_summary.json`

## Comportamiento al sobrescribir

Si la carpeta de salida ya existe y contiene archivos, el script pregunta si queres sobrescribirlos.

- Responder `s` o `si` continua con la exportacion.
- Responder `n` o dejar la respuesta vacia cancela la ejecucion.
- Usar `--force` evita la pregunta.

## Nota

Si el script no encuentra un token valido, termina con error y muestra un ejemplo de uso para definir `SONAR_TOKEN`.
