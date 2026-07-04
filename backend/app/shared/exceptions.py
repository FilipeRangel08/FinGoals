"""
⚠️ Exceções de domínio — FinGoals
=================================
Os services levantam estas exceções (regra de negócio, sem HTTP). O handler
global em main.py as traduz para respostas HTTP, mantendo as camadas separadas.
"""


class DomainError(Exception):
    """Base das exceções de negócio. `status_code` é mapeado para HTTP."""

    status_code: int = 400

    def __init__(self, message: str | None = None) -> None:
        self.message = message or self.__class__.__name__
        super().__init__(self.message)


class EmailAlreadyExistsError(DomainError):
    status_code = 409


class InvalidCredentialsError(DomainError):
    status_code = 401


class NoActiveHouseholdError(DomainError):
    status_code = 403
