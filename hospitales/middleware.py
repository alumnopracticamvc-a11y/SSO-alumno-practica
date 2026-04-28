import threading

_thread_locals = threading.local()


def set_current_user(user):
    _thread_locals.user = user


def get_current_user():
    return getattr(_thread_locals, 'user', None)


class CurrentUserMiddleware:
    """Middleware that saves the current request user in thread-local storage.

    Add 'hospitales.middleware.CurrentUserMiddleware' near the top of MIDDLEWARE in settings.py.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        try:
            set_current_user(getattr(request, 'user', None))
        except Exception:
            set_current_user(None)
        response = self.get_response(request)
        return response
