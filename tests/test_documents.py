import io

from tests.conftest import make_file


def upload(client, token, filename='report.pdf', content=b'file content'):
    data = {'file': (io.BytesIO(content), filename)}
    return client.post(
        '/api/documents/upload',
        data=data,
        content_type='multipart/form-data',
        headers={'Authorization': f'Bearer {token}'}
    )


def test_upload_success(client, alice_token):
    resp = upload(client, alice_token)
    assert resp.status_code == 201
    assert 'id' in resp.json
    assert resp.json['filename'].startswith('alice_')


def test_list_documents(client, alice_token):
    upload(client, alice_token, 'doc1.pdf')
    upload(client, alice_token, 'doc2.pdf')
    resp = client.get('/api/documents/', headers={'Authorization': f'Bearer {alice_token}'})
    assert resp.status_code == 200
    assert len(resp.json) >= 2


def test_upload_requires_auth(client):
    resp = upload(client, 'bad-token')
    assert resp.status_code == 401


def test_get_own_document(client, alice_token):
    up = upload(client, alice_token, 'myfile.pdf', b'hello')
    doc_id = up.json['id']
    resp = client.get(f'/api/documents/{doc_id}', headers={'Authorization': f'Bearer {alice_token}'})
    assert resp.status_code == 200


def test_delete_own_document(client, alice_token):
    up = upload(client, alice_token, 'todelete.pdf')
    doc_id = up.json['id']
    resp = client.delete(f'/api/documents/{doc_id}', headers={'Authorization': f'Bearer {alice_token}'})
    assert resp.status_code == 200


def test_delete_other_document_forbidden(client, alice_token, admin_token):
    up = upload(client, admin_token, 'admin_private.pdf')
    doc_id = up.json['id']
    resp = client.delete(f'/api/documents/{doc_id}', headers={'Authorization': f'Bearer {alice_token}'})
    assert resp.status_code == 403


def test_admin_can_delete_any_document(client, alice_token, admin_token):
    up = upload(client, alice_token, 'alicefile.pdf')
    doc_id = up.json['id']
    resp = client.delete(f'/api/documents/{doc_id}', headers={'Authorization': f'Bearer {admin_token}'})
    assert resp.status_code == 200
