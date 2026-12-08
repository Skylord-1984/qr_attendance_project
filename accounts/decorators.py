from functools import wraps
from django.http import HttpResponseForbidden
from django.contrib.auth.views import redirect_to_login


def role_required(*allowed_roles):

    def decorator(view_func):

        @wraps(view_func)
        def wrapper(request, *args, **kwargs):

            if not request.user.is_authenticated:
                return redirect_to_login(
                    request.get_full_path(),
                    login_url='login'
                )

            if request.user.role not in allowed_roles:
                return HttpResponseForbidden(
                    "You are not allowed to access this page."
                )

            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator