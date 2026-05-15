#!/usr/bin/env python3
"""
Construye una matriz booleana de presencia de métricas por implementación.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Dict, Iterable, List

from metric_definitions import DEFAULT_METRICS_DIR, DEFAULT_OUTPUT_DIR, SECTIONS


DEFAULT_OUTPUT_CSV = DEFAULT_OUTPUT_DIR / "metrics_presence_matrix.csv"
DEFAULT_OUTPUT_MD = DEFAULT_OUTPUT_DIR / "metrics_presence_matrix.md"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Genera una matriz booleana de presencia de métricas por implementación."
    )
    parser.add_argument(
        "--metrics-dir",
        default=str(DEFAULT_METRICS_DIR),
        help="Directorio que contiene las subcarpetas con project_measures.csv.",
    )
    parser.add_argument(
        "--output-csv",
        default=str(DEFAULT_OUTPUT_CSV),
        help="Ruta del CSV consolidado a generar.",
    )
    parser.add_argument(
        "--output-md",
        default=str(DEFAULT_OUTPUT_MD),
        help="Ruta del Markdown consolidado a generar.",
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


def load_metric_presence(project_measures_path: Path) -> Dict[str, bool]:
    presence: Dict[str, bool] = {}

    with project_measures_path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            metric = (row.get("metric") or "").strip()
            value = (row.get("value") or "").strip()
            if metric:
                presence[metric] = bool(value)

    return presence


def collect_projects(metrics_dir: Path) -> Dict[str, Dict[str, bool]]:
    projects: Dict[str, Dict[str, bool]] = {}

    for implementation_dir in iter_implementations(metrics_dir):
        measures_path = implementation_dir / "project_measures.csv"
        if measures_path.exists():
            projects[normalize_implementation_name(implementation_dir.name)] = load_metric_presence(
                measures_path
            )

    return projects


def write_csv(output_csv: Path, projects: Dict[str, Dict[str, bool]]) -> None:
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    project_names = list(projects)
    fieldnames = ["section_id", "section_name", "metric_name", "metric_key", *project_names]

    with output_csv.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()

        for section in SECTIONS:
            for metric in section.metrics:
                row = {
                    "section_id": section.index,
                    "section_name": section.name,
                    "metric_name": metric.label,
                    "metric_key": metric.key,
                }
                for project_name in project_names:
                    row[project_name] = str(projects[project_name].get(metric.key, False)).lower()
                writer.writerow(row)


def write_markdown(output_md: Path, projects: Dict[str, Dict[str, bool]]) -> None:
    output_md.parent.mkdir(parents=True, exist_ok=True)
    project_names = list(projects)
    lines: List[str] = []
    lines.append("# Matriz de presencia de metricas\n")
    lines.append(
        "Se marca `true` cuando la metrica existe en `project_measures.csv` y tiene un valor no vacio; en caso contrario, `false`.\n"
    )

    for section in SECTIONS:
        lines.append(f"## {section.index} {section.name}\n")
        header = ["Metric", "Key", *project_names]
        separator = ["---"] * len(header)
        lines.append(f"| {' | '.join(header)} |")
        lines.append(f"| {' | '.join(separator)} |")

        for metric in section.metrics:
            row = [metric.label, f"`{metric.key}`"]
            for project_name in project_names:
                row.append("true" if projects[project_name].get(metric.key, False) else "false")
            lines.append(f"| {' | '.join(row)} |")

        lines.append("")

    output_md.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    args = parse_args()
    metrics_dir = resolve_path(args.metrics_dir)
    output_csv = resolve_path(args.output_csv)
    output_md = resolve_path(args.output_md)

    if not metrics_dir.exists():
        raise SystemExit(f"No existe el directorio de metricas: {metrics_dir}")

    projects = collect_projects(metrics_dir)
    if not projects:
        raise SystemExit(
            f"No se encontraron implementaciones con project_measures.csv en: {metrics_dir}"
        )

    write_csv(output_csv, projects)
    write_markdown(output_md, projects)

    print(f"CSV generado: {output_csv}")
    print(f"Markdown generado: {output_md}")
    print(f"Implementaciones procesadas: {', '.join(projects)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
