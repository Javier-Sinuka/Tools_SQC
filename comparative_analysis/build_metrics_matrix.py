#!/usr/bin/env python3
"""
Genera matrices comparativas de metricas por implementacion.

Tipos soportados:
- boolean: indica si una metrica existe y tiene `value` no vacio.
- value: conserva el valor exacto de `project_measures.csv`.
- both: genera ambas matrices.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Dict, Iterable, List, Sequence

import pandas as pd

from excel_formatting import apply_matrix_formatting
from metric_definitions import DEFAULT_METRICS_DIR, DEFAULT_OUTPUT_DIR, SECTIONS


MATRIX_TYPES = ("boolean", "value", "both")
FORMAT_CHOICES = ("csv", "md", "xlsx", "all")

OUTPUT_CONFIG = {
    "boolean": {
        "folder": "boolean_matrix",
        "basename": "metrics_presence_matrix",
        "title": "Matriz de presencia de metricas",
        "description": (
            "Se marca `true` cuando la metrica existe en `project_measures.csv` "
            "y tiene un valor no vacio; en caso contrario, `false`."
        ),
    },
    "value": {
        "folder": "value_matrix",
        "basename": "metrics_value_matrix",
        "title": "Matriz de valores de metricas",
        "description": (
            "Cada celda muestra el valor de `project_measures.csv`. "
            "Si la metrica no existe o su valor esta vacio, la celda queda vacia."
        ),
    },
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Genera matrices comparativas booleanas o de valores."
    )
    parser.add_argument(
        "--metrics-dir",
        default=str(DEFAULT_METRICS_DIR),
        help="Directorio que contiene las subcarpetas con project_measures.csv.",
    )
    parser.add_argument(
        "--output-dir",
        default=str(DEFAULT_OUTPUT_DIR),
        help=(
            "Directorio base donde se guardan los resultados. El script crea "
            "subcarpetas boolean_matrix/ y/o value_matrix/ segun corresponda."
        ),
    )
    parser.add_argument(
        "--matrix-type",
        choices=MATRIX_TYPES,
        default="both",
        help="Tipo de matriz a generar.",
    )
    parser.add_argument(
        "--formats",
        nargs="+",
        choices=FORMAT_CHOICES,
        default=["all"],
        help="Formatos a generar. Usa 'all' para CSV, Markdown y Excel.",
    )
    return parser.parse_args()


def resolve_path(path_str: str) -> Path:
    return Path(path_str).expanduser().resolve()


def normalize_implementation_name(folder_name: str) -> str:
    return folder_name.upper()


def iter_implementations(metrics_dir: Path) -> Iterable[Path]:
    for path in sorted(metrics_dir.iterdir()):
        if path.is_dir():
            yield path


def normalize_formats(formats: Sequence[str]) -> List[str]:
    if "all" in formats:
        return ["csv", "md", "xlsx"]
    return list(dict.fromkeys(formats))


def normalize_matrix_types(matrix_type: str) -> List[str]:
    if matrix_type == "both":
        return ["boolean", "value"]
    return [matrix_type]


def load_metric_values(project_measures_path: Path) -> Dict[str, str]:
    values: Dict[str, str] = {}

    with project_measures_path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            metric = (row.get("metric") or "").strip()
            value = (row.get("value") or "").strip()
            if metric:
                values[metric] = value

    return values


def collect_projects(metrics_dir: Path) -> Dict[str, Dict[str, str]]:
    projects: Dict[str, Dict[str, str]] = {}

    for implementation_dir in iter_implementations(metrics_dir):
        measures_path = implementation_dir / "project_measures.csv"
        if measures_path.exists():
            projects[normalize_implementation_name(implementation_dir.name)] = load_metric_values(
                measures_path
            )

    return projects


def build_rows(projects: Dict[str, Dict[str, str]], matrix_type: str) -> List[Dict[str, str]]:
    project_names = list(projects)
    rows: List[Dict[str, str]] = []

    for section in SECTIONS:
        for metric in section.metrics:
            row = {
                "section_id": section.index,
                "section_name": section.name,
                "metric_name": metric.label,
                "metric_key": metric.key,
            }
            for project_name in project_names:
                value = projects[project_name].get(metric.key, "")
                if matrix_type == "boolean":
                    row[project_name] = str(bool(value)).lower()
                else:
                    row[project_name] = value
            rows.append(row)

    return rows


def output_paths(output_dir: Path, matrix_type: str) -> Dict[str, Path]:
    config = OUTPUT_CONFIG[matrix_type]
    matrix_dir = output_dir / config["folder"]
    basename = config["basename"]
    return {
        "dir": matrix_dir,
        "csv": matrix_dir / f"{basename}.csv",
        "md": matrix_dir / f"{basename}.md",
        "xlsx": matrix_dir / f"{basename}.xlsx",
    }


def write_csv(output_csv: Path, rows: List[Dict[str, str]], project_names: List[str]) -> None:
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["section_id", "section_name", "metric_name", "metric_key", *project_names]

    with output_csv.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def escape_markdown_cell(value: str) -> str:
    return value.replace("\n", " ").replace("|", "\\|")


def write_markdown(
    output_md: Path,
    rows: List[Dict[str, str]],
    project_names: List[str],
    matrix_type: str,
) -> None:
    output_md.parent.mkdir(parents=True, exist_ok=True)
    config = OUTPUT_CONFIG[matrix_type]
    lines: List[str] = [f"# {config['title']}\n", f"{config['description']}\n"]

    section_rows: Dict[str, List[Dict[str, str]]] = {}
    for row in rows:
        section_rows.setdefault(row["section_name"], []).append(row)

    for section in SECTIONS:
        lines.append(f"## {section.index} {section.name}\n")
        header = ["Metric", "Key", *project_names]
        separator = ["---"] * len(header)
        lines.append(f"| {' | '.join(header)} |")
        lines.append(f"| {' | '.join(separator)} |")

        for row in section_rows.get(section.name, []):
            md_row = [row["metric_name"], f"`{row['metric_key']}`"]
            md_row.extend(escape_markdown_cell(row[project_name]) for project_name in project_names)
            lines.append(f"| {' | '.join(md_row)} |")

        lines.append("")

    output_md.write_text("\n".join(lines), encoding="utf-8")


def write_excel(
    output_xlsx: Path,
    rows: List[Dict[str, str]],
    project_names: List[str],
    matrix_type: str,
) -> None:
    output_xlsx.parent.mkdir(parents=True, exist_ok=True)
    dataframe = pd.DataFrame(rows)
    export_columns = ["section_name", "metric_name", *project_names]
    export_frame = dataframe[export_columns].rename(
        columns={
            "section_name": "Section",
            "metric_name": "Metric",
        }
    )

    with pd.ExcelWriter(output_xlsx, engine="openpyxl") as writer:
        export_frame.to_excel(writer, sheet_name="Matrix", index=False)

    apply_matrix_formatting(output_xlsx, value_mode=(matrix_type == "value"))


def generate_matrix(
    projects: Dict[str, Dict[str, str]],
    output_dir: Path,
    matrix_type: str,
    formats: Sequence[str],
) -> None:
    project_names = list(projects)
    rows = build_rows(projects, matrix_type)
    paths = output_paths(output_dir, matrix_type)

    if "csv" in formats:
        write_csv(paths["csv"], rows, project_names)
        print(f"CSV generado: {paths['csv']}")

    if "md" in formats:
        write_markdown(paths["md"], rows, project_names, matrix_type)
        print(f"Markdown generado: {paths['md']}")

    if "xlsx" in formats:
        write_excel(paths["xlsx"], rows, project_names, matrix_type)
        print(f"Excel generado: {paths['xlsx']}")


def main() -> int:
    args = parse_args()
    metrics_dir = resolve_path(args.metrics_dir)
    output_dir = resolve_path(args.output_dir)
    formats = normalize_formats(args.formats)

    if not metrics_dir.exists():
        raise SystemExit(f"No existe el directorio de metricas: {metrics_dir}")

    projects = collect_projects(metrics_dir)
    if not projects:
        raise SystemExit(
            f"No se encontraron implementaciones con project_measures.csv en: {metrics_dir}"
        )

    for matrix_type in normalize_matrix_types(args.matrix_type):
        generate_matrix(projects, output_dir, matrix_type, formats)

    print(f"Implementaciones procesadas: {', '.join(projects)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
