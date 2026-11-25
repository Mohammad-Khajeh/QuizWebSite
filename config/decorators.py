from functools import wraps
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden


def required_role(*roles):
    def decorator(view_func):
        @login_required
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if request.user.role not in roles:
                return HttpResponseForbidden("شما اجازه دسترسی به این صفحه را ندارید.")

            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator