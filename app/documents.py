import os

from flask import Blueprint, current_app, jsonify, request, send_file

from . import db
from .auth import get_current_user_payload
from .models import Document, User

docs_bp = Blueprint('documents', __name__)


@docs_bp.route('/', methods=['GET'])
def list_documents():
    payload = get_current_user_payload(request)
    if not payload:
        return jsonify({'error': 'Unauthorized'}), 401

    docs = Document.query.filter_by(owner_id=payload['user_id']).all()
    return jsonify([
        {'id': d.id, 'filename': d.filename, 'size': d.size}
        for d in docs
    ])


@docs_bp.route('/<int:doc_id>', methods=['GET'])
def get_document(doc_id):
    payload = get_current_user_payload(request)
    if not payload:
        return jsonify({'error': 'Unauthorized'}), 401

    doc = Document.query.get_or_404(doc_id)
    user = User.query.get(payload['user_id'])

    # VULNERABILITY: ownership check uses a filename prefix without a separator.
    # Example: user "ali" passes the check for a file named "alice_report.pdf"
    # because "alice_report.pdf".startswith("ali") is True.
    # The correct guard would be: doc.filename.startswith(user.username + "_")
    if payload['role'] != 'admin' and not doc.filename.startswith(user.username):
        return jsonify({'error': 'Forbidden'}), 403

    filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], doc.filename)
    if not os.path.exists(filepath):
        return jsonify({'error': 'File not found on disk'}), 404
    return send_file(filepath)


@docs_bp.route('/upload', methods=['POST'])
def upload_document():
    payload = get_current_user_payload(request)
    if not payload:
        return jsonify({'error': 'Unauthorized'}), 401

    file = request.files.get('file')
    if not file or file.filename == '':
        return jsonify({'error': 'No file provided'}), 400

    user = User.query.get(payload['user_id'])
    file_data = file.read()
    file_size = len(file_data)

    max_bytes = current_app.config['MAX_QUOTA_MB'] * 1024 * 1024

    # VULNERABILITY: TOCTOU race condition.
    # The quota check and the file write are two separate, non-atomic steps.
    # If two requests arrive simultaneously, both can pass the quota check
    # before either has incremented quota_used, allowing the user to exceed
    # their limit and potentially overwrite each other's files.
    if user.quota_used + file_size > max_bytes:
        return jsonify({'error': 'Storage quota exceeded'}), 400

    filename = f"{user.username}_{file.filename}"
    filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)

    with open(filepath, 'wb') as f:
        f.write(file_data)

    doc = Document(filename=filename, owner_id=user.id, size=file_size)
    db.session.add(doc)
    user.quota_used += file_size
    db.session.commit()

    return jsonify({'id': doc.id, 'filename': filename}), 201


@docs_bp.route('/<int:doc_id>', methods=['DELETE'])
def delete_document(doc_id):
    payload = get_current_user_payload(request)
    if not payload:
        return jsonify({'error': 'Unauthorized'}), 401

    doc = Document.query.get_or_404(doc_id)

    if doc.owner_id != payload['user_id'] and payload['role'] != 'admin':
        return jsonify({'error': 'Forbidden'}), 403

    filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], doc.filename)
    if os.path.exists(filepath):
        os.remove(filepath)

    db.session.delete(doc)
    db.session.commit()
    return jsonify({'message': 'Document deleted'})
