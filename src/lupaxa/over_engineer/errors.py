"""Errors for generation, configuration, analysis, and optional AI providers."""

from __future__ import annotations


class OverEngineerError(Exception):
    """Base error for over-engineer."""


class ConfigError(OverEngineerError):
    """The configuration or a custom template is invalid."""


class UsageError(OverEngineerError):
    """The request cannot be generated as asked."""


class AnalysisError(OverEngineerError):
    """A project could not be read for analysis."""


class AiError(OverEngineerError):
    """An explicitly enabled AI provider failed or returned unusable output."""
