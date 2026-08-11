"""Transparent, offline scoring for structured AI-tool evaluation cases."""

from .evaluator import evaluate_suite
from .validation import ValidationError, load_json, validate_case_suite, validate_responses

__all__ = [
    "ValidationError",
    "evaluate_suite",
    "load_json",
    "validate_case_suite",
    "validate_responses",
]

__version__ = "0.1.0"
