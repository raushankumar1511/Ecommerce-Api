import logging
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.exceptions import InvalidToken
from django.http import Http404
from django.core.exceptions import PermissionDenied

logger = logging.getLogger("django")


def format_dict_error_data(error_data):
    if "detail" in error_data:
        return error_data["detail"]

    if "non_field_errors" in error_data:
        formatted_error = error_data["non_field_errors"]
        if isinstance(formatted_error, list) and len(formatted_error) == 1:
            return formatted_error[0]
        return formatted_error

    formatted_error = {}
    for field, messages in error_data.items():
        if field in ["code", "messages"]:
            continue
        if isinstance(messages, list):
            formatted_error[field] = messages[0] if len(messages) == 1 else messages
        else:
            formatted_error[field] = messages

    return formatted_error if formatted_error else str(error_data)


def format_error_data(error_data):

    if isinstance(error_data, dict):
        return format_dict_error_data(error_data)

    elif isinstance(error_data, list):
        return error_data[0] if len(error_data) == 1 else error_data
    else:
        return str(error_data)


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    logger.error(f"Exception occurred: {exc}", exc_info=True)

    if isinstance(exc, InvalidToken):
        return Response(
            {
                "error": "Authentication token is invalid or expired",
                "status_code": response.status_code,
            },
            status=response.status_code,
        )

    if response is not None:
        error_data = response.data

        formatted_error = format_error_data(error_data)

        formatted_response = {
            "error": formatted_error,
            "status_code": response.status_code,
        }
        return Response(formatted_response, status=response.status_code)

    if isinstance(exc, Http404):
        formatted_response = {
            "error": "Not found",
            "status_code": status.HTTP_404_NOT_FOUND,
        }
        return Response(formatted_response, status=status.HTTP_404_NOT_FOUND)

    elif isinstance(exc, PermissionDenied):
        formatted_response = {
            "error": "Permission denied",
            "status_code": status.HTTP_403_FORBIDDEN,
        }
        return Response(formatted_response, status=status.HTTP_403_FORBIDDEN)

    formatted_response = {
        "error": "Internal server error",
        "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
    }
    return Response(formatted_response, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
