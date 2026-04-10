from flask import Blueprint, jsonify, request
from werkzeug.security import generate_password_hash

from . import db
from .auth import get_current_user_payload
from .models import User

users_bp = Blueprint('users', __name__)


@users_bp.route('/profile', methods=['GET'])
def get_profile():
    payload = get_current_user_payload(request)
    if not payload:
        return jsonify({'error': 'Unauthorized'}), 401

    user = User.query.get(payload['user_id'])
    return jsonify({
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'role': user.role,
        'quota_used': user.quota_used
    })


@users_bp.route('/profile', methods=['PUT'])
def update_profile():
    payload = get_current_user_payload(request)
    if not payload:
        return jsonify({'error': 'Unauthorized'}), 401

    user = User.query.get(payload['user_id'])
    data = request.json

    # VULNERABILITY: mass assignment — no whitelist of allowed fields.
    # Any field present on the User model can be overwritten, including
    # sensitive ones like `role` or `quota_used`.
    # A regular user can escalate to admin by sending {"role": "admin"}.
    for key, value in data.items():
        if hasattr(user, key) and key != 'id':
            setattr(user, key, value)

    db.session.commit()
    return jsonify({'message': 'Profile updated'})


@users_bp.route('/admin/users', methods=['GET'])
def list_users():
    payload = get_current_user_payload(request)
    if not payload or payload['role'] != 'admin':
        return jsonify({'error': 'Forbidden'}), 403

    users = User.query.all()
    return jsonify([
        {'id': u.id, 'username': u.username, 'email': u.email, 'role': u.role}
        for u in users
    ])


@users_bp.route('/admin/users/<int:user_id>/role', methods=['PUT'])
def set_user_role(user_id):
    payload = get_current_user_payload(request)
    if not payload or payload['role'] != 'admin':
        return jsonify({'error': 'Forbidden'}), 403

    user = User.query.get_or_404(user_id)
    user.role = request.json.get('role', user.role)
    db.session.commit()
    return jsonify({'message': f'Role updated to {user.role}'})
