from rest_framework.views import exception_handler as drf_default_handler
from rest_framework.response import Response
from rest_framework import status


def drf_exception_handler(exc, context):
    """
    Оборачиваем стандартный DRF handler.
    НИЧЕГО не делаем, если DRF уже вернул Response.
    На «неизвестные» исключения отдаём аккуратный 500.
    """
    response = drf_default_handler(exc, context)
    if response is None:
        # неизвестная ошибка
        return Response(
            {"error": {"code": "server_error", "detail": "Internal Server Error"}},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    code = "error"
    if 400 <= response.status_code < 500:
        mapping = {
            400: "validation_error",
            401: "unauthorized",
            403: "forbidden",
            404: "not_found",
        }
        code = mapping.get(response.status_code, "client_error")
        data = {"error": {"code": code, "detail": response.data}}
        response.data = data
        return response

    # 5xx из DRF оставляем как есть, чтобы не накосячить
    return response
