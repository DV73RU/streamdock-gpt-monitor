
class CodexError(Exception):
    """Базовая ошибка приложения."""


class CodexNotFoundError(CodexError):
    """Codex CLI не найден."""


class CodexTimeoutError(CodexError):
    """Превышено время ожидания ответа."""


class CodexConnectionError(CodexError):
    """Ошибка взаимодействия с Codex."""


class CodexResponseError(CodexError):
    """Codex вернул ошибку JSON-RPC."""


class CodexParseError(CodexError):
    """Некорректная структура данных."""
