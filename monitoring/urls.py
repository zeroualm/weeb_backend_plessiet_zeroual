from django.urls import path

from .views import sentry_error,health_check

app_name = 'monitoring'

urlpatterns = [
    path('sentry-error/', sentry_error, name='sentry-error'),
    path('health/', health_check, name='health_check'),
]
