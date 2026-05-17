class LibraryError(Exception):
    """Base class for all domain errors."""
    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class NotFoundError(LibraryError):
    pass


class ConflictError(LibraryError):
    pass


class BusinessRuleError(LibraryError):
    pass
