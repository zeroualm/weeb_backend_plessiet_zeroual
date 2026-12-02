from decouple import config

ENV = config('DJANGO_ENV', default='dev').lower()

if ENV == 'prod':
    from .prod import * 
else:
    from .dev import * 
