class BaseAppException(Exception):
    """Base exception class for application errors."""

    def __init__(self, message: str, status_code: int = 500):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class AccountNotFoundException(BaseAppException):
    """Raised when requested account ID is not found."""

    def __init__(self, account_id: str):
        super().__init__(f"Account with ID '{account_id}' was not found.", status_code=404)


class TicketNotFoundException(BaseAppException):
    """Raised when ticket is not found."""

    def __init__(self, ticket_id: str):
        super().__init__(f"Ticket with ID '{ticket_id}' was not found.", status_code=404)


class RAGException(BaseAppException):
    """Raised when vector search or document retrieval fails."""

    def __init__(self, message: str):
        super().__init__(f"RAG Error: {message}", status_code=500)


class LLMException(BaseAppException):
    """Raised when LLM call fails or returns invalid response."""

    def __init__(self, message: str):
        super().__init__(f"LLM Error: {message}", status_code=500)
