from rest_framework import status
from rest_framework.views import exception_handler as drf_exception_handler


def api_exception_handler(exc, context):
    response = drf_exception_handler(exc, context)
    if response is None:
        return None

    response_data = response.data
    detail = response_data.get('detail') if isinstance(response_data, dict) else None
    if response.status_code == status.HTTP_400_BAD_REQUEST:
        code = 'validation_error'
        message = 'Request validation failed.'
        details = response_data
    elif response.status_code == status.HTTP_401_UNAUTHORIZED:
        code = 'authentication_required'
        message = str(detail or 'Authentication credentials were not provided or are invalid.')
        details = None
    elif response.status_code == status.HTTP_403_FORBIDDEN:
        code = 'permission_denied'
        message = str(detail or 'You do not have permission to perform this action.')
        details = None
    elif response.status_code == status.HTTP_404_NOT_FOUND:
        code = 'not_found'
        message = str(detail or 'The requested resource was not found.')
        details = None
    elif response.status_code == status.HTTP_409_CONFLICT:
        code = 'conflict'
        message = str(detail or 'The request conflicts with an existing resource.')
        details = None
    else:
        code = 'request_error'
        message = str(detail or 'The request could not be completed.')
        details = response_data if detail is None else None

    response.data = {
        'error': {
            'code': code,
            'message': message,
            'details': details,
        }
    }
    return response
