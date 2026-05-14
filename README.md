# Exportador de metricas de SonarQube Cloud

Este proyecto contiene el script [export_sonar_metrics.py](/home/javier/Documents/HDTNProject/sqc/tools_sqc/export_sonar_metrics.py), cuya funcion es descargar metricas de un proyecto de SonarQube Cloud y exportarlas a archivos `JSON` y `CSV`.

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

Indica el `project key` del proyecto en SonarQube Cloud que queres consultar.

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
