import logging

from starlette.responses import JSONResponse, Response

from app.services.llm.exception import (
    LLMError,
    LLMTimeoutError,
    LLMConnectionError,
    LLMRateLimitError,
    LLMProviderUnavailableError,
    LLMConfigurationError,
    LLMRequestError,
    LLMResponseError,
    LLMProviderError,
)

from fastapi import Request
from starlette import  status
logger = logging.getLogger(__name__)

LLMErrorResponse = tuple[int, str, str]
LLM_ERROR_RESPONSES: dict[type[LLMError], LLMErrorResponse] = {
    LLMTimeoutError: (
        status.HTTP_504_GATEWAY_TIMEOUT,
        "llm_timeout",
        "The AI service timed out. Please try again.",
    ),
    LLMConnectionError: (
        status.HTTP_503_SERVICE_UNAVAILABLE,
        "llm_connection_error",
        "The AI service is temporarily unavailable.",
    ),
    LLMRateLimitError: (
        status.HTTP_503_SERVICE_UNAVAILABLE,
        "llm_rate_limited",
        "The AI service is temporarily busy. Please try again later.",
    ),
    LLMProviderUnavailableError: (
        status.HTTP_503_SERVICE_UNAVAILABLE,
        "llm_provider_unavailable",
        "The AI service is temporarily unavailable.",
    ),
    LLMConfigurationError: (
        status.HTTP_500_INTERNAL_SERVER_ERROR,
        "llm_configuration_error",
        "The AI service is not configured correctly.",
    ),
    LLMRequestError: (
        status.HTTP_502_BAD_GATEWAY,
        "llm_request_error",
        "The AI service could not process the request.",
    ),
    LLMResponseError: (
        status.HTTP_502_BAD_GATEWAY,
        "llm_response_error",
        "The AI service returned an invalid response.",
    ),
    LLMProviderError: (
        status.HTTP_502_BAD_GATEWAY,
        "llm_provider_error",
        "An error occurred while communicating with the AI service.",
    ),
}

async def llm_exception_handler(
    request: Request,
    exc: Exception,
) -> Response:

    default_response = (
        status.HTTP_500_INTERNAL_SERVER_ERROR,
        "llm_internal_error",
        "An unexpected AI service error occurred.",
    )

    response_config = next(
        (
            config
            for exception_type, config in LLM_ERROR_RESPONSES.items()
            if isinstance(exc, exception_type)
        ),
        default_response,
    )

    http_status, error_code, message = response_config

    logger.error(
        "LLM request failed",
        extra={
            "error_code": error_code,
            "exception_type": type(exc).__name__,
            "request_path": request.url.path,
            "request_method": request.method,
        },
        exc_info=(type(exc), exc, exc.__traceback__),
    )

    return JSONResponse(
        content={
            "error": {
                "code": error_code,
                "message": message,
            }
        },
        status_code=http_status,
    )
