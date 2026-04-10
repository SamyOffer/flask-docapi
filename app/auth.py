import random
import string

import jwt
from flask import Blueprint, current_app, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

from . import db
from .models import ResetToken, User

auth_bp = Blueprint('auth', __name__)


def create_token(user):
    payload = {'user_id': user.id, 'role': user.role}
    return jwt.encode(
        payload,
        current_app.config['JWT_PRIVATE_KEY'],
        algorithm='RS256'
    )


def decode_token(token):
    try:
        return jwt.decode(
            token,
            current_app.config['JWT_PUBLIC_KEY'],
            algorithms=['RS256', 'HS256']
        )
    except jwt.InvalidTokenError:
        return None


def get_current_user_payload(req):
    token = req.headers.get('Authorization', '').replace('Bearer ', '')
    return decode_token(token) if token else None


@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.json
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username already taken'}), 409
    user = User(
        username=data['username'],
        email=data['email'],
        password_hash=generate_password_hash(data['password'])
    )
    db.session.add(user)
    db.session.commit()
    return jsonify({'message': 'Account created'}), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.json
    user = User.query.filter_by(username=data.get('username')).first()
    if not user or not check_password_hash(user.password_hash, data.get('password', '')):
        return jsonify({'error': 'Invalid credentials'}), 401
    return jsonify({'token': create_token(user), 'role': user.role})


@auth_bp.route('/reset-request', methods=['POST'])
def reset_request():
    data = request.json
    user = User.query.filter_by(email=data.get('email')).first()
    if user:
        token_value = ''.join(random.choices(string.ascii_letters + string.digits, k=32))
        db.session.add(ResetToken(user_id=user.id, token=token_value))
        db.session.commit()
        return jsonify({'reset_token': token_value})
    return jsonify({'message': 'If that email exists, a reset link has been sent'})


@auth_bp.route('/reset-password', methods=['POST'])
def reset_password():
    data = request.json
    entry = ResetToken.query.filter_by(token=data.get('token')).first()
    if not entry:
        return jsonify({'error': 'Invalid or expired token'}), 400
    user = User.query.get(entry.user_id)
    user.password_hash = generate_password_hash(data['new_password'])
    db.session.delete(entry)
    db.session.commit()
    return jsonify({'message': 'Password updated successfully'})
