
accesslog = '-'
workers = 1
bind = "0.0.0.0:8000"
# bind = "unix:/run/gunicorn.sock"
raw_env = [
    'DJANGO_SECRET_KEY=_',
    'DJANGO_DEBUG=True']
