import io
import os
import tempfile

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from werkzeug.security import generate_password_hash

from app import create_app, db
from app.models import User


def generate_rsa_keys():
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.TraditionalOpenSSL,
        encryption_algorithm=serialization.NoEncryption()
    ).decode()
    public_pem = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    ).decode()
    return private_pem, public_pem


@pytest.fixture(scope='session')
def rsa_keys():
    return generate_rsa_keys()


@pytest.fixture
def app(rsa_keys, tmp_path):
    private_pem, public_pem = rsa_keys
    db_path = tmp_path / 'test.db'
    upload_dir = tmp_path / 'uploads'
    upload_dir.mkdir()

    test_app = create_app({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': f'sqlite:///{db_path}',
        'UPLOAD_FOLDER': str(upload_dir),
        'JWT_PRIVATE_KEY': private_pem,
        'JWT_PUBLIC_KEY': public_pem,
        'MAX_QUOTA_MB': 10,
    })

    with test_app.app_context():
        db.create_all()
        _seed_users()

    yield test_app


def _seed_users():
    admin = User(
        username='admin',
        email='admin@corp.internal',
        password_hash=generate_password_hash('Admin1234!'),
        role='admin'
    )
    alice = User(
        username='alice',
        email='alice@corp.internal',
        password_hash=generate_password_hash('Alice1234!'),
        role='user'
    )
    bob = User(
        username='bob',
        email='bob@corp.internal',
        password_hash=generate_password_hash('Bob1234!'),
        role='viewer'
    )
    db.session.add_all([admin, alice, bob])
    db.session.commit()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def alice_token(client):
    resp = client.post('/api/auth/login', json={'username': 'alice', 'password': 'Alice1234!'})
    return resp.json['token']


@pytest.fixture
def admin_token(client):
    resp = client.post('/api/auth/login', json={'username': 'admin', 'password': 'Admin1234!'})
    return resp.json['token']


@pytest.fixture
def bob_token(client):
    resp = client.post('/api/auth/login', json={'username': 'bob', 'password': 'Bob1234!'})
    return resp.json['token']


def make_file(name='report.pdf', content=b'dummy content'):
    return (io.BytesIO(content), name)
