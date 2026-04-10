def test_register_success(client):
    resp = client.post('/api/auth/register', json={
        'username': 'charlie',
        'email': 'charlie@corp.internal',
        'password': 'Charlie1234!'
    })
    assert resp.status_code == 201
    assert resp.json['message'] == 'Account created'


def test_register_duplicate_username(client):
    resp = client.post('/api/auth/register', json={
        'username': 'alice',
        'email': 'other@corp.internal',
        'password': 'pass'
    })
    assert resp.status_code == 409


def test_login_success(client):
    resp = client.post('/api/auth/login', json={
        'username': 'alice',
        'password': 'Alice1234!'
    })
    assert resp.status_code == 200
    assert 'token' in resp.json


def test_login_wrong_password(client):
    resp = client.post('/api/auth/login', json={
        'username': 'alice',
        'password': 'wrongpass'
    })
    assert resp.status_code == 401


def test_login_unknown_user(client):
    resp = client.post('/api/auth/login', json={
        'username': 'nobody',
        'password': 'pass'
    })
    assert resp.status_code == 401


def test_reset_request_known_email(client):
    resp = client.post('/api/auth/reset-request', json={'email': 'alice@corp.internal'})
    assert resp.status_code == 200
    assert 'reset_token' in resp.json


def test_reset_request_unknown_email(client):
    resp = client.post('/api/auth/reset-request', json={'email': 'ghost@corp.internal'})
    assert resp.status_code == 200  # Should not reveal whether the email exists


def test_reset_password_flow(client):
    # Request a reset token
    resp = client.post('/api/auth/reset-request', json={'email': 'bob@corp.internal'})
    token = resp.json['reset_token']

    # Use token to change password
    resp = client.post('/api/auth/reset-password', json={
        'token': token,
        'new_password': 'NewBob1234!'
    })
    assert resp.status_code == 200

    # Login with new password
    resp = client.post('/api/auth/login', json={
        'username': 'bob',
        'password': 'NewBob1234!'
    })
    assert resp.status_code == 200


def test_reset_invalid_token(client):
    resp = client.post('/api/auth/reset-password', json={
        'token': 'invalidtoken000',
        'new_password': 'hacked'
    })
    assert resp.status_code == 400
