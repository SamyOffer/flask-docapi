"""Run this script once to generate the RSA key pair used for JWT signing.

Usage:
    python keys/generate_keys.py
"""
import os

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

KEYS_DIR = os.path.dirname(os.path.abspath(__file__))


def main():
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)

    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.TraditionalOpenSSL,
        encryption_algorithm=serialization.NoEncryption()
    )
    public_pem = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )

    with open(os.path.join(KEYS_DIR, 'private.pem'), 'wb') as f:
        f.write(private_pem)
    with open(os.path.join(KEYS_DIR, 'public.pem'), 'wb') as f:
        f.write(public_pem)

    print("Keys generated: keys/private.pem and keys/public.pem")


if __name__ == '__main__':
    main()
