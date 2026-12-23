"""Custom exception classes for the Student & Internship Management System."""


class SIMSError(Exception):
    """Base exception for application-specific errors."""


class DuplicateIDError(SIMSError):
    """Raised when attempting to register a record with an ID that already exists."""


class RecordNotFoundError(SIMSError):
    """Raised when a requested student, internship, or record is not found."""


class ValidationError(SIMSError):
    """Raised when user input or loaded data fails validation rules."""
