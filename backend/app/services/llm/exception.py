class LLMError(Exception):
    """Base exception for LLM-related failures."""


class LLMTimeoutError(LLMError):
    """The LLM request exceeded its timeout."""


class LLMConnectionError(LLMError):
    """Unable to communicate with the LLM provider."""


class LLMRateLimitError(LLMError):
    """The LLM provider rate limit was exceeded."""


class LLMProviderUnavailableError(LLMError):
    """The LLM provider is temporarily unavailable."""


class LLMConfigurationError(LLMError):
    """The LLM provider configuration is invalid."""


class LLMRequestError(LLMError):
    """The LLM provider rejected the request."""


class LLMProviderError(LLMError):
    """An unexpected LLM provider error occurred."""

class LLMResponseError(LLMError):
    """The LLM provider returned an invalid or unusable response."""