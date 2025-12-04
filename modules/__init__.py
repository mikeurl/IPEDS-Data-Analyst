# IPEDS Fall Enrollment Assistant Modules
"""
This package contains the core modules for the IPEDS Fall Enrollment Assistant:
- database: SQLite database generation with synthetic student data
- queries: IPEDS query engine for Parts A, B, C, E, F
- documentation: IPEDS terminology and definitions lookup
- pdf_generator: Professional PDF report generation
"""

from .database import create_database, get_connection
from .queries import (
    generate_part_a,
    generate_part_b,
    generate_part_c,
    generate_part_e,
    generate_part_f,
)
from .documentation import get_definition, get_all_definitions
from .pdf_generator import generate_ipeds_report

__all__ = [
    "create_database",
    "get_connection",
    "generate_part_a",
    "generate_part_b",
    "generate_part_c",
    "generate_part_e",
    "generate_part_f",
    "get_definition",
    "get_all_definitions",
    "generate_ipeds_report",
]
