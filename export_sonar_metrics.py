#!/usr/bin/env python3
"""
Exportador modular de métricas desde SonarQube Cloud.

Salida:
  ./metrics/
    metrics_catalog.json
    metrics_catalog.csv
    project_measures.json
    project_measures.csv
    files_measures.json
    files_measures_long.csv
    files_measures_wide.csv
    directories_measures.json
    directories_measures_long.csv
    directories_measures_wide.csv
    history.json
    history.csv
    issues.json
    issues.csv
    quality_gate.json
    quality_gate.csv
    export_summary.json

Uso:
  export SONAR_TOKEN="tu_token"
  python3 export_sonar_metrics.py
  python3 export_sonar_metrics.py --project-key "<PROJECT_KEY>" --output-dir "metrics/"
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple


BASE_URL = "https://sonarcloud.io"

DEFAULT_PROJECT_KEY = os.environ.get("SONAR_PROJECT_KEY")
DEFAULT_BRANCH = os.environ.get("SONAR_BRANCH")

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_OUTPUT_DIR = Path(os.environ.get("SONAR_OUTPUT_DIR", "metrics"))
OUTPUT_DIR = SCRIPT_DIR / DEFAULT_OUTPUT_DIR

PAGE_SIZE = 500


METRIC_GROUPS: Dict[str, List[str]] = {
    "size": [
        "ncloc",
        "lines",
        "files",
        "functions",
        "statements",
        "comment_lines",
        "comment_lines_density",
    ],
    "complexity": [
        "complexity",
        "cognitive_complexity",
    ],
    "maintainability": [
        "code_smells",
        "new_code_smells",
        "sqale_index",
        "new_technical_debt",
        "sqale_debt_ratio",
        "new_sqale_debt_ratio",
        "sqale_rating",
        "new_maintainability_rating",
    ],
    "reliability": [
        "bugs",
        "new_bugs",
        "reliability_rating",
        "new_reliability_rating",
        "reliability_remediation_effort",
    ],
    "security": [
        "vulnerabilities",
        "new_vulnerabilities",
        "security_rating",
        "new_security_rating",
        "security_remediation_effort",
    ],
    "security_review": [
        "security_hotspots",
        "new_security_hotspots",
        "security_hotspots_reviewed",
        "new_security_hotspots_reviewed",
        "security_review_rating",
        "new_security_review_rating",
    ],
    "coverage": [
        "coverage",
        "new_coverage",
        "line_coverage",
        "branch_coverage",
        "lines_to_cover",
        "uncovered_lines",
        "conditions_to_cover",
        "uncovered_conditions",
    ],
    "duplications": [
        "duplicated_lines",
        "duplicated_blocks",
        "duplicated_files",
        "duplicated_lines_density",
        "new_duplicated_lines_density",
    ],
    "issues": [
        "violations",
        "new_violations",
        "open_issues",
        "accepted_issues",
        "false_positive_issues",
        "blocker_violations",
        "critical_violations",
        "major_violations",
        "minor_violations",
        "info_violations",
    ],
    "quality_gate": [
        "alert_status",
        "quality_gate_details",
    ],
}


# Métricas recomendadas para archivos/directorios.
# No todas las métricas aplican igual a todos los niveles; el script filtra
# automáticamente las que existan en el catálogo de SonarQube Cloud.
COMPONENT_TREE_METRICS = [
    "ncloc",
    "lines",
    "functions",
    "statements",
    "complexity",
    "cognitive_complexity",
    "coverage",
    "line_coverage",
    "branch_coverage",
    "duplicated_lines_density",
    "bugs",
    "vulnerabilities",
    "security_hotspots",
    "code_smells",
    "violations",
    "sqale_index",
    "reliability_rating",
    "security_rating",
    "sqale_rating",
]


HISTORY_METRICS = [
    "bugs",
    "vulnerabilities",
    "security_hotspots",
    "code_smells",
    "coverage",
    "line_coverage",
    "branch_coverage",
    "duplicated_lines_density",
    "ncloc",
    "complexity",
    "cognitive_complexity",
    "sqale_index",
    "violations",
]


def flatten_metric_groups(metric_groups: Dict[str, List[str]]) -> List[str]:
    """Devuelve una lista única de métricas preservando el orden."""
    seen = set()
    metrics = []

    for group_metrics in metric_groups.values():
        for metric in group_metrics:
            if metric not in seen:
                seen.add(metric)
                metrics.append(metric)

    return metrics


def build_metric_to_group(metric_groups: Dict[str, List[str]]) -> Dict[str, str]:
    """Mapea cada métrica a su categoría recomendada."""
    mapping = {}

    for group_name, group_metrics in metric_groups.items():
        for metric in group_metrics:
            mapping[metric] = group_name

    return mapping


def chunked(items: Sequence[str], size: int) -> Iterable[List[str]]:
    """Divide una lista en grupos pequeños para evitar URLs demasiado largas."""
    for index in range(0, len(items), size):
        yield list(items[index:index + size])


def resolve_output_dir(output_dir_arg: str) -> Path:
    output_dir = Path(output_dir_arg).expanduser()
    if not output_dir.is_absolute():
        output_dir = SCRIPT_DIR / output_dir
    return output_dir


def ensure_output_dir(output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)


def confirm_overwrite_if_needed(output_dir: Path, force: bool) -> None:
    if force or not output_dir.exists():
        return

    existing_files = sorted(path for path in output_dir.iterdir() if path.is_file())
    if not existing_files:
        return

    while True:
        answer = input(
            f"La carpeta '{output_dir}' ya contiene métricas. "
            "¿Deseas sobreescribirlas? [s/N]: "
        ).strip().lower()

        if answer in {"s", "si", "sí"}:
            return

        if answer in {"", "n", "no"}:
            raise RuntimeError("Exportación cancelada por el usuario.")

        print("Respuesta no válida. Ingresá 's' para sí o 'n' para no.")


def save_json(path: Path, data: Any) -> None:
    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)


def write_csv(path: Path, rows: List[Dict[str, Any]], fieldnames: List[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def build_url(base_url: str, endpoint: str, params: Dict[str, Any]) -> str:
    cleaned_base = base_url.rstrip("/")
    cleaned_endpoint = endpoint.lstrip("/")

    encoded_params = urllib.parse.urlencode(
        {key: value for key, value in params.items() if value not in (None, "")},
        doseq=True,
    )

    return f"{cleaned_base}/{cleaned_endpoint}?{encoded_params}"


def api_get(
    *,
    base_url: str,
    endpoint: str,
    token: str,
    params: Dict[str, Any],
    timeout: int = 90,
) -> Dict[str, Any]:
    """Ejecuta un GET autenticado contra la Web API de SonarQube Cloud."""
    url = build_url(base_url, endpoint, params)

    request = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/json",
            "User-Agent": "sqc-metrics-exporter/1.0",
        },
        method="GET",
    )

    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read().decode("utf-8")
            return json.loads(raw) if raw else {}

    except urllib.error.HTTPError as error:
        body = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(
            f"HTTP {error.code} llamando a {endpoint}\n"
            f"URL: {url}\n"
            f"Respuesta: {body}"
        ) from error

    except urllib.error.URLError as error:
        raise RuntimeError(f"Error de red llamando a {endpoint}: {error}") from error


def add_branch(params: Dict[str, Any], branch: Optional[str]) -> Dict[str, Any]:
    if branch:
        params["branch"] = branch
    return params


def extract_paging(data: Dict[str, Any]) -> Tuple[int, int, int]:
    """
    Extrae paginación de respuestas Sonar.
    Algunas respuestas usan 'paging'; otras podrían no traerlo.
    """
    paging = data.get("paging") or {}

    page_index = int(paging.get("pageIndex", paging.get("p", 1)))
    page_size = int(paging.get("pageSize", paging.get("ps", PAGE_SIZE)))
    total = int(paging.get("total", 0))

    return page_index, page_size, total


def fetch_metrics_catalog(base_url: str, token: str) -> List[Dict[str, Any]]:
    """Descarga el catálogo de métricas disponibles en SonarQube Cloud."""
    all_metrics: List[Dict[str, Any]] = []
    page = 1

    while True:
        data = api_get(
            base_url=base_url,
            endpoint="/api/metrics/search",
            token=token,
            params={"p": page, "ps": PAGE_SIZE},
        )

        metrics = data.get("metrics", [])
        all_metrics.extend(metrics)

        _, page_size, total = extract_paging(data)

        if not metrics:
            break

        if total and page * page_size >= total:
            break

        # Si no hay metadatos de paginación, evitamos loop infinito.
        if not total:
            break

        page += 1

    return all_metrics


def write_metrics_catalog(metrics_catalog: List[Dict[str, Any]]) -> None:
    rows = []

    for metric in metrics_catalog:
        rows.append({
            "key": metric.get("key", ""),
            "name": metric.get("name", ""),
            "domain": metric.get("domain", ""),
            "type": metric.get("type", ""),
            "description": metric.get("description", ""),
            "direction": metric.get("direction", ""),
            "qualitative": metric.get("qualitative", ""),
            "hidden": metric.get("hidden", ""),
        })

    write_csv(
        OUTPUT_DIR / "metrics_catalog.csv",
        rows,
        [
            "key",
            "name",
            "domain",
            "type",
            "description",
            "direction",
            "qualitative",
            "hidden",
        ],
    )


def available_metrics(
    requested_metrics: Sequence[str],
    catalog_keys: set[str],
) -> List[str]:
    """Filtra métricas pedidas dejando solo las disponibles."""
    return [metric for metric in requested_metrics if metric in catalog_keys]


def fetch_project_measures(
    *,
    base_url: str,
    token: str,
    project_key: str,
    branch: Optional[str],
    metric_keys: Sequence[str],
) -> Dict[str, Any]:
    """Descarga métricas globales del proyecto."""
    combined_measures: List[Dict[str, Any]] = []
    component_data: Dict[str, Any] = {}

    for metric_chunk in chunked(list(metric_keys), 25):
        params = add_branch(
            {
                "component": project_key,
                "metricKeys": ",".join(metric_chunk),
            },
            branch,
        )

        data = api_get(
            base_url=base_url,
            endpoint="/api/measures/component",
            token=token,
            params=params,
        )

        component = data.get("component", {})
        if component and not component_data:
            component_data = {
                "key": component.get("key", project_key),
                "name": component.get("name", ""),
                "qualifier": component.get("qualifier", ""),
                "branch": branch,
            }

        combined_measures.extend(component.get("measures", []))

    return {
        "component": {
            **component_data,
            "measures": combined_measures,
        }
    }


def write_project_measures(
    project_measures: Dict[str, Any],
    metric_to_group: Dict[str, str],
) -> None:
    rows = []

    component = project_measures.get("component", {})

    for measure in component.get("measures", []):
        metric = measure.get("metric", "")

        rows.append({
            "project": component.get("key", ""),
            "branch": component.get("branch", ""),
            "category": metric_to_group.get(metric, "other"),
            "metric": metric,
            "value": measure.get("value", ""),
            "bestValue": measure.get("bestValue", ""),
        })

    write_csv(
        OUTPUT_DIR / "project_measures.csv",
        rows,
        ["project", "branch", "category", "metric", "value", "bestValue"],
    )


def merge_component_measures(
    components_by_key: Dict[str, Dict[str, Any]],
    component: Dict[str, Any],
) -> None:
    """
    Fusiona medidas de un componente obtenido en varios requests.
    La clave puede ser 'key'; si no existe, usamos path/name como fallback.
    """
    component_key = (
        component.get("key")
        or component.get("path")
        or component.get("name")
    )

    if not component_key:
        return

    if component_key not in components_by_key:
        components_by_key[component_key] = {
            **component,
            "measures": [],
        }

    existing_metric_names = {
        measure.get("metric")
        for measure in components_by_key[component_key].get("measures", [])
    }

    for measure in component.get("measures", []):
        metric_name = measure.get("metric")
        if metric_name and metric_name not in existing_metric_names:
            components_by_key[component_key]["measures"].append(measure)
            existing_metric_names.add(metric_name)


def fetch_component_tree(
    *,
    base_url: str,
    token: str,
    project_key: str,
    branch: Optional[str],
    qualifiers: str,
    metric_keys: Sequence[str],
) -> Dict[str, Any]:
    """
    Descarga métricas por componente.

    qualifiers:
      FIL = archivos
      DIR = directorios

    Nota:
      /api/measures/component_tree en SonarQube Cloud limita metricKeys
      a 15 valores por request. Por eso hacemos requests por bloques
      y fusionamos las medidas por componente.
    """
    components_by_key: Dict[str, Dict[str, Any]] = {}
    metric_chunks = list(chunked(list(metric_keys), 15))

    for metric_chunk in metric_chunks:
        page = 1

        while True:
            params = add_branch(
                {
                    "component": project_key,
                    "qualifiers": qualifiers,
                    "metricKeys": ",".join(metric_chunk),
                    "p": page,
                    "ps": PAGE_SIZE,
                },
                branch,
            )

            data = api_get(
                base_url=base_url,
                endpoint="/api/measures/component_tree",
                token=token,
                params=params,
            )

            components = data.get("components", [])

            for component in components:
                merge_component_measures(components_by_key, component)

            _, page_size, total = extract_paging(data)

            if not components:
                break

            if total and page * page_size >= total:
                break

            if not total:
                break

            page += 1

    return {
        "project": project_key,
        "branch": branch,
        "qualifiers": qualifiers,
        "components": list(components_by_key.values()),
    }


def measures_to_dict(measures: List[Dict[str, Any]]) -> Dict[str, Any]:
    return {measure.get("metric", ""): measure.get("value", "") for measure in measures}


def write_component_tree_long(
    *,
    data: Dict[str, Any],
    output_file: Path,
    component_label: str,
) -> None:
    rows = []

    for component in data.get("components", []):
        for measure in component.get("measures", []):
            rows.append({
                component_label: component.get("name", ""),
                "key": component.get("key", ""),
                "path": component.get("path", ""),
                "qualifier": component.get("qualifier", ""),
                "metric": measure.get("metric", ""),
                "value": measure.get("value", ""),
                "bestValue": measure.get("bestValue", ""),
            })

    write_csv(
        output_file,
        rows,
        [component_label, "key", "path", "qualifier", "metric", "value", "bestValue"],
    )


def write_component_tree_wide(
    *,
    data: Dict[str, Any],
    output_file: Path,
    component_label: str,
    metric_keys: Sequence[str],
) -> None:
    rows = []

    for component in data.get("components", []):
        measure_values = measures_to_dict(component.get("measures", []))

        row = {
            component_label: component.get("name", ""),
            "key": component.get("key", ""),
            "path": component.get("path", ""),
            "qualifier": component.get("qualifier", ""),
        }

        for metric in metric_keys:
            row[metric] = measure_values.get(metric, "")

        rows.append(row)

    fieldnames = [component_label, "key", "path", "qualifier", *metric_keys]
    write_csv(output_file, rows, fieldnames)


def fetch_history(
    *,
    base_url: str,
    token: str,
    project_key: str,
    branch: Optional[str],
    metric_keys: Sequence[str],
) -> Dict[str, Any]:
    """Descarga historial de métricas."""
    combined_measures: List[Dict[str, Any]] = []

    for metric_chunk in chunked(list(metric_keys), 10):
        params = add_branch(
            {
                "component": project_key,
                "metrics": ",".join(metric_chunk),
                "ps": 1000,
            },
            branch,
        )

        data = api_get(
            base_url=base_url,
            endpoint="/api/measures/search_history",
            token=token,
            params=params,
        )

        combined_measures.extend(data.get("measures", []))

    return {
        "project": project_key,
        "branch": branch,
        "measures": combined_measures,
    }


def write_history(history: Dict[str, Any]) -> None:
    rows = []

    for measure in history.get("measures", []):
        metric = measure.get("metric", "")

        for item in measure.get("history", []):
            rows.append({
                "project": history.get("project", ""),
                "branch": history.get("branch", ""),
                "metric": metric,
                "date": item.get("date", ""),
                "value": item.get("value", ""),
            })

    write_csv(
        OUTPUT_DIR / "history.csv",
        rows,
        ["project", "branch", "metric", "date", "value"],
    )


def fetch_issues(
    *,
    base_url: str,
    token: str,
    project_key: str,
    branch: Optional[str],
) -> Dict[str, Any]:
    """Descarga issues paginados del proyecto."""
    all_issues: List[Dict[str, Any]] = []
    page = 1
    total = 0

    while True:
        params = add_branch(
            {
                "componentKeys": project_key,
                "p": page,
                "ps": PAGE_SIZE,
                "additionalFields": "_all",
            },
            branch,
        )

        data = api_get(
            base_url=base_url,
            endpoint="/api/issues/search",
            token=token,
            params=params,
        )

        issues = data.get("issues", [])
        all_issues.extend(issues)

        _, page_size, total = extract_paging(data)

        if not issues:
            break

        if total and page * page_size >= total:
            break

        if not total:
            break

        page += 1

    return {
        "project": project_key,
        "branch": branch,
        "total": total if total else len(all_issues),
        "issues": all_issues,
    }


def format_issue_impacts(issue: Dict[str, Any], field: str) -> str:
    values = []

    for impact in issue.get("impacts", []) or []:
        value = impact.get(field)
        if value:
            values.append(value)

    return ";".join(values)


def write_issues(issues_data: Dict[str, Any]) -> None:
    rows = []

    for issue in issues_data.get("issues", []):
        text_range = issue.get("textRange") or {}

        rows.append({
            "key": issue.get("key", ""),
            "type": issue.get("type", ""),
            "severity": issue.get("severity", ""),
            "cleanCodeAttribute": issue.get("cleanCodeAttribute", ""),
            "softwareQualities": format_issue_impacts(issue, "softwareQuality"),
            "impactSeverities": format_issue_impacts(issue, "severity"),
            "status": issue.get("status", ""),
            "resolution": issue.get("resolution", ""),
            "component": issue.get("component", ""),
            "project": issue.get("project", ""),
            "line": issue.get("line", text_range.get("startLine", "")),
            "rule": issue.get("rule", ""),
            "message": issue.get("message", ""),
            "debt": issue.get("debt", ""),
            "effort": issue.get("effort", ""),
            "author": issue.get("author", ""),
            "creationDate": issue.get("creationDate", ""),
            "updateDate": issue.get("updateDate", ""),
            "tags": ";".join(issue.get("tags", []) or []),
        })

    write_csv(
        OUTPUT_DIR / "issues.csv",
        rows,
        [
            "key",
            "type",
            "severity",
            "cleanCodeAttribute",
            "softwareQualities",
            "impactSeverities",
            "status",
            "resolution",
            "component",
            "project",
            "line",
            "rule",
            "message",
            "debt",
            "effort",
            "author",
            "creationDate",
            "updateDate",
            "tags",
        ],
    )


def fetch_quality_gate(
    *,
    base_url: str,
    token: str,
    project_key: str,
    branch: Optional[str],
) -> Dict[str, Any]:
    params = add_branch({"projectKey": project_key}, branch)

    return api_get(
        base_url=base_url,
        endpoint="/api/qualitygates/project_status",
        token=token,
        params=params,
    )


def write_quality_gate(quality_gate: Dict[str, Any]) -> None:
    project_status = quality_gate.get("projectStatus", {})
    rows = []

    for condition in project_status.get("conditions", []) or []:
        rows.append({
            "status": project_status.get("status", ""),
            "metric": condition.get("metricKey", ""),
            "comparator": condition.get("comparator", ""),
            "actualValue": condition.get("actualValue", ""),
            "errorThreshold": condition.get("errorThreshold", ""),
            "periodIndex": condition.get("periodIndex", ""),
        })

    if not rows:
        rows.append({
            "status": project_status.get("status", ""),
            "metric": "",
            "comparator": "",
            "actualValue": "",
            "errorThreshold": "",
            "periodIndex": "",
        })

    write_csv(
        OUTPUT_DIR / "quality_gate.csv",
        rows,
        ["status", "metric", "comparator", "actualValue", "errorThreshold", "periodIndex"],
    )


def print_written_files() -> None:
    print("\nArchivos generados:")
    for path in sorted(OUTPUT_DIR.glob("*")):
        size_kb = path.stat().st_size / 1024
        try:
            display_path = path.relative_to(SCRIPT_DIR)
        except ValueError:
            display_path = path
        print(f"  - {display_path} ({size_kb:.1f} KB)")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Exporta métricas detalladas desde SonarQube Cloud."
    )

    parser.add_argument(
        "--project-key",
        default=DEFAULT_PROJECT_KEY,
        help=f"Project key de SonarQube Cloud. Default: {DEFAULT_PROJECT_KEY}",
    )

    parser.add_argument(
        "--output-dir",
        default=str(DEFAULT_OUTPUT_DIR),
        help=(
            "Directorio de salida para las métricas. "
            f"Si es relativo, se resuelve desde {SCRIPT_DIR}. "
            f"Default: {DEFAULT_OUTPUT_DIR}"
        ),
    )

    parser.add_argument(
        "--branch",
        default=DEFAULT_BRANCH,
        help=(
            "Rama a consultar. "
            "Si no se indica, se usa la rama principal del proyecto en SonarQube Cloud. "
            f"Default actual: {DEFAULT_BRANCH}"
        ),
    )

    parser.add_argument(
        "--base-url",
        default=BASE_URL,
        help=f"URL base de SonarQube Cloud. Default: {BASE_URL}",
    )

    parser.add_argument(
        "--token",
        default=os.environ.get("SONAR_TOKEN"),
        help="Token de SonarQube Cloud. Recomendado: usar variable de entorno SONAR_TOKEN.",
    )

    parser.add_argument(
        "--force",
        action="store_true",
        help="Sobrescribe métricas existentes en el directorio de salida sin pedir confirmación.",
    )

    return parser.parse_args()


def main() -> int:
    global OUTPUT_DIR

    args = parse_args()

    if not args.token:
        print(
            "ERROR: No se encontró SONAR_TOKEN.\n"
            "Ejemplo:\n"
            "  export SONAR_TOKEN=\"tu_token\"\n"
            "  python3 export_sonar_metrics.py",
            file=sys.stderr,
        )
        return 1

    OUTPUT_DIR = resolve_output_dir(args.output_dir)

    try:
        confirm_overwrite_if_needed(OUTPUT_DIR, args.force)
    except RuntimeError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1

    ensure_output_dir(OUTPUT_DIR)

    started_at = time.strftime("%Y-%m-%dT%H:%M:%S%z")

    metric_to_group = build_metric_to_group(METRIC_GROUPS)
    requested_project_metrics = flatten_metric_groups(METRIC_GROUPS)

    print("Descargando catálogo de métricas...")
    metrics_catalog = fetch_metrics_catalog(args.base_url, args.token)
    catalog_keys = {metric.get("key", "") for metric in metrics_catalog}

    save_json(OUTPUT_DIR / "metrics_catalog.json", {"metrics": metrics_catalog})
    write_metrics_catalog(metrics_catalog)

    project_metrics = available_metrics(requested_project_metrics, catalog_keys)
    tree_metrics = available_metrics(COMPONENT_TREE_METRICS, catalog_keys)
    history_metrics = available_metrics(HISTORY_METRICS, catalog_keys)

    missing_project_metrics = sorted(set(requested_project_metrics) - set(project_metrics))

    print(f"Métricas disponibles solicitadas: {len(project_metrics)}")
    if missing_project_metrics:
        print("Métricas solicitadas no disponibles en este proyecto/instancia:")
        for metric in missing_project_metrics:
            print(f"  - {metric}")

    print("Exportando métricas globales del proyecto...")
    project_measures = fetch_project_measures(
        base_url=args.base_url,
        token=args.token,
        project_key=args.project_key,
        branch=args.branch,
        metric_keys=project_metrics,
    )
    save_json(OUTPUT_DIR / "project_measures.json", project_measures)
    write_project_measures(project_measures, metric_to_group)

    print("Exportando métricas por archivo...")
    files_measures = fetch_component_tree(
        base_url=args.base_url,
        token=args.token,
        project_key=args.project_key,
        branch=args.branch,
        qualifiers="FIL",
        metric_keys=tree_metrics,
    )
    save_json(OUTPUT_DIR / "files_measures.json", files_measures)
    write_component_tree_long(
        data=files_measures,
        output_file=OUTPUT_DIR / "files_measures_long.csv",
        component_label="file",
    )
    write_component_tree_wide(
        data=files_measures,
        output_file=OUTPUT_DIR / "files_measures_wide.csv",
        component_label="file",
        metric_keys=tree_metrics,
    )

    print("Exportando métricas por directorio...")
    directories_measures = fetch_component_tree(
        base_url=args.base_url,
        token=args.token,
        project_key=args.project_key,
        branch=args.branch,
        qualifiers="DIR",
        metric_keys=tree_metrics,
    )
    save_json(OUTPUT_DIR / "directories_measures.json", directories_measures)
    write_component_tree_long(
        data=directories_measures,
        output_file=OUTPUT_DIR / "directories_measures_long.csv",
        component_label="directory",
    )
    write_component_tree_wide(
        data=directories_measures,
        output_file=OUTPUT_DIR / "directories_measures_wide.csv",
        component_label="directory",
        metric_keys=tree_metrics,
    )

    print("Exportando historial de métricas...")
    history = fetch_history(
        base_url=args.base_url,
        token=args.token,
        project_key=args.project_key,
        branch=args.branch,
        metric_keys=history_metrics,
    )
    save_json(OUTPUT_DIR / "history.json", history)
    write_history(history)

    print("Exportando issues detallados...")
    issues = fetch_issues(
        base_url=args.base_url,
        token=args.token,
        project_key=args.project_key,
        branch=args.branch,
    )
    save_json(OUTPUT_DIR / "issues.json", issues)
    write_issues(issues)

    print("Exportando Quality Gate...")
    quality_gate = fetch_quality_gate(
        base_url=args.base_url,
        token=args.token,
        project_key=args.project_key,
        branch=args.branch,
    )
    save_json(OUTPUT_DIR / "quality_gate.json", quality_gate)
    write_quality_gate(quality_gate)

    summary = {
        "started_at": started_at,
        "finished_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "base_url": args.base_url,
        "project_key": args.project_key,
        "branch": args.branch,
        "output_dir": str(OUTPUT_DIR),
        "metrics_catalog_count": len(metrics_catalog),
        "project_metrics_requested": requested_project_metrics,
        "project_metrics_exported": project_metrics,
        "project_metrics_missing": missing_project_metrics,
        "tree_metrics_exported": tree_metrics,
        "history_metrics_exported": history_metrics,
        "files_exported": len(files_measures.get("components", [])),
        "directories_exported": len(directories_measures.get("components", [])),
        "issues_exported": len(issues.get("issues", [])),
        "quality_gate_status": quality_gate.get("projectStatus", {}).get("status", ""),
    }

    save_json(OUTPUT_DIR / "export_summary.json", summary)

    print_written_files()
    print("\nExportación finalizada correctamente.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
