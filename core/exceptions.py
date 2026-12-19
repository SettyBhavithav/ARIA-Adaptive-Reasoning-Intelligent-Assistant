"""
ARIA V2 - Exception Hierarchy
Structured, typed domain exceptions for error classification and self-correction.
"""

class AriaError(Exception):
    """Base exception for all ARIA domain errors."""
    def __init__(self, message: str, recoverable: bool = False, details: dict = None):
        super().__init__(message)
        self.message = message
        self.recoverable = recoverable
        self.details = details or {}

class SecurityPolicyError(AriaError):
    """Raised when an operation is rejected by policy engine."""
    pass

class ConfirmationDeniedError(AriaError):
    """Raised when user denies explicit confirmation for sensitive action."""
    pass

class ToolExecutionError(AriaError):
    """Raised when a tool encounters an unrecoverable execution failure."""
    pass

class ProviderUnavailableError(AriaError):
    """Raised when an LLM provider times out or fails health check."""
    pass

class AcousticError(AriaError):
    """Raised when microphone or audio hardware fails."""
    pass

class StorageError(AriaError):
    """Raised when database or vector persistence fails."""
    pass
