from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie

@ensure_csrf_cookie
def index(request):
    """
    This view renders the main index.html file, which is the entry point
    for the React single-page application. Django serves this file, and
    then React Router takes over the routing on the client side.
    """
    return render(request, 'index.html')

