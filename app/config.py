import os

BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
KEYS_DIR = os.path.join(BASE_DIR, 'keys')


def _load_key(filename):
    path = os.path.join(KEYS_DIR, filename)
    if os.path.exists(path):
        with open(path) as f:
            return f.read()
    return None


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'super-secret-dev-key-2024')
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        f'sqlite:///{os.path.join(BASE_DIR, "docapi.db")}'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER', os.path.join(BASE_DIR, 'uploads'))
    MAX_QUOTA_MB = int(os.environ.get('MAX_QUOTA_MB', 50))

    JWT_PRIVATE_KEY = _load_key('private.pem')
    JWT_PUBLIC_KEY = _load_key('public.pem')
