from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List


BASE_DIR = Path(__file__).resolve().parent
TOOLS_DIR = BASE_DIR.parent
DEFAULT_METRICS_DIR = TOOLS_DIR / "metrics"
DEFAULT_OUTPUT_DIR = BASE_DIR / "output"


@dataclass(frozen=True)
class MetricDefinition:
    label: str
    key: str


@dataclass(frozen=True)
class SectionDefinition:
    index: str
    name: str
    metrics: List[MetricDefinition]


SECTIONS: List[SectionDefinition] = [
    SectionDefinition(
        index="1.1",
        name="Reliability",
        metrics=[
            MetricDefinition("Bugs", "bugs"),
            MetricDefinition("Bugs on new code", "new_bugs"),
            MetricDefinition("Reliability rating", "reliability_rating"),
            MetricDefinition("Reliability rating on new code", "new_reliability_rating"),
            MetricDefinition("Reliability remediation effort", "reliability_remediation_effort"),
            MetricDefinition(
                "Reliability remediation effort on new code",
                "new_reliability_remediation_effort",
            ),
        ],
    ),
    SectionDefinition(
        index="1.2",
        name="Security",
        metrics=[
            MetricDefinition("Vulnerabilities", "vulnerabilities"),
            MetricDefinition("Vulnerabilities on new code", "new_vulnerabilities"),
            MetricDefinition("Security rating", "security_rating"),
            MetricDefinition("Security rating on new code", "new_security_rating"),
            MetricDefinition("Security remediation effort", "security_remediation_effort"),
            MetricDefinition(
                "Security remediation effort on new code",
                "new_security_remediation_effort",
            ),
        ],
    ),
    SectionDefinition(
        index="1.3",
        name="Security Review",
        metrics=[
            MetricDefinition("Security hotspots", "security_hotspots"),
            MetricDefinition("Security hotspots on new code", "new_security_hotspots"),
            MetricDefinition("Security hotspots reviewed", "security_hotspots_reviewed"),
            MetricDefinition(
                "New security hotspots reviewed",
                "new_security_hotspots_reviewed",
            ),
            MetricDefinition("Security review rating", "security_review_rating"),
            MetricDefinition(
                "Security review rating on new code",
                "new_security_review_rating",
            ),
        ],
    ),
    SectionDefinition(
        index="1.4",
        name="Maintainability",
        metrics=[
            MetricDefinition("Code smells", "code_smells"),
            MetricDefinition("Code smells on new code", "new_code_smells"),
            MetricDefinition("Technical debt", "sqale_index"),
            MetricDefinition("Technical debt on new code", "new_technical_debt"),
            MetricDefinition("Technical debt ratio", "sqale_debt_ratio"),
            MetricDefinition("Technical debt ratio on new code", "new_sqale_debt_ratio"),
            MetricDefinition("Maintainability rating", "sqale_rating"),
            MetricDefinition(
                "Maintainability rating on new code",
                "new_maintainability_rating",
            ),
        ],
    ),
    SectionDefinition(
        index="1.5",
        name="Coverage",
        metrics=[
            MetricDefinition("Coverage", "coverage"),
            MetricDefinition("Coverage on new code", "new_coverage"),
            MetricDefinition("Lines to cover", "lines_to_cover"),
            MetricDefinition("Lines to cover on new code", "new_lines_to_cover"),
            MetricDefinition("Uncovered lines", "uncovered_lines"),
            MetricDefinition("Uncovered lines on new code", "new_uncovered_lines"),
            MetricDefinition("Line coverage", "line_coverage"),
            MetricDefinition("Line coverage on new code", "new_line_coverage"),
            MetricDefinition("Condition coverage / Branch coverage", "branch_coverage"),
            MetricDefinition("Condition coverage on new code", "new_branch_coverage"),
            MetricDefinition("Uncovered conditions", "uncovered_conditions"),
            MetricDefinition("Uncovered conditions on new code", "new_uncovered_conditions"),
            MetricDefinition("Conditions by line", "conditions_by_line"),
            MetricDefinition("Covered conditions by line", "covered_conditions_by_line"),
            MetricDefinition("Line coverage hits", "coverage_line_hist_data"),
            MetricDefinition("Condition coverage hits", "branch_coverage_hits_data"),
        ],
    ),
    SectionDefinition(
        index="1.6",
        name="Unit Tests",
        metrics=[
            MetricDefinition("Unit tests", "tests"),
            MetricDefinition("Unit test errors", "test_errors"),
            MetricDefinition("Unit test failures", "test_failures"),
            MetricDefinition("Skipped unit tests", "skipped_tests"),
            MetricDefinition("Unit tests duration", "test_execution_time"),
            MetricDefinition("Unit test success density", "test_success_density"),
        ],
    ),
    SectionDefinition(
        index="1.7",
        name="Duplications",
        metrics=[
            MetricDefinition("Duplicated lines density", "duplicated_lines_density"),
            MetricDefinition("Duplicated lines density on new code", "new_duplicated_lines_density"),
            MetricDefinition("Duplicated lines", "duplicated_lines"),
            MetricDefinition("Duplicated lines on new code", "new_duplicated_lines"),
            MetricDefinition("Duplicated blocks", "duplicated_blocks"),
            MetricDefinition("Duplicated blocks on new code", "new_duplicated_blocks"),
            MetricDefinition("Duplicated files", "duplicated_files"),
        ],
    ),
    SectionDefinition(
        index="1.8",
        name="Size",
        metrics=[
            MetricDefinition("New lines", "new_lines"),
            MetricDefinition("Lines of code", "ncloc"),
            MetricDefinition("Lines", "lines"),
            MetricDefinition("Statements", "statements"),
            MetricDefinition("Functions", "functions"),
            MetricDefinition("Classes", "classes"),
            MetricDefinition("Files", "files"),
            MetricDefinition("Comment lines", "comment_lines"),
            MetricDefinition("Comments (%)", "comment_lines_density"),
            MetricDefinition("Lines of code per language", "ncloc_language_distribution"),
            MetricDefinition("Projects", "projects"),
        ],
    ),
    SectionDefinition(
        index="1.9",
        name="Complexity",
        metrics=[
            MetricDefinition("Cyclomatic complexity", "complexity"),
            MetricDefinition("Cognitive complexity", "cognitive_complexity"),
        ],
    ),
    SectionDefinition(
        index="1.10",
        name="Issues",
        metrics=[
            MetricDefinition("Issues", "violations"),
            MetricDefinition("Issues on new code", "new_violations"),
            MetricDefinition("Accepted issues", "accepted_issues"),
            MetricDefinition("Accepted issues on new code", "new_accepted_issues"),
            MetricDefinition("Open issues", "open_issues"),
            MetricDefinition("False positive issues", "false_positive_issues"),
            MetricDefinition("Blocker issues, software quality", "software_quality_blocker_issues"),
            MetricDefinition("High issues, software quality", "software_quality_high_issues"),
            MetricDefinition("Medium issues, software quality", "software_quality_medium_issues"),
            MetricDefinition("Low issues, software quality", "software_quality_low_issues"),
            MetricDefinition("Info issues, software quality", "software_quality_info_issues"),
            MetricDefinition("Blocker issues, type", "blocker_violations"),
            MetricDefinition("Critical issues, type", "critical_violations"),
            MetricDefinition("Major issues, type", "major_violations"),
            MetricDefinition("Minor issues, type", "minor_violations"),
            MetricDefinition("Info issues, type", "info_violations"),
        ],
    ),
    SectionDefinition(
        index="1.11",
        name="Quality Gate",
        metrics=[
            MetricDefinition("Quality gate status", "alert_status"),
            MetricDefinition("Quality gate details", "quality_gate_details"),
        ],
    ),
]
