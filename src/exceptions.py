"""Custom exception types used across the application."""

from __future__ import annotations


class ProductivityError(Exception):
    """Base class for expected application errors."""


class ValidationError(ProductivityError):
    """Raised when user input or stored data fails validation."""


class TaskNotFoundError(ProductivityError):
    """Raised when a requested task ID does not exist."""


class StorageError(ProductivityError):
    """Raised when task data cannot be read from or written to disk."""


class AnalysisError(ProductivityError):
    """Raised when productivity analysis cannot be completed."""
