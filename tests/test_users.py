def auth(token):
    return {'Authorization': f'Bearer {token}'}


def test_get_profile(client, alice_token):
    resp = client.get('/api/users/profile', headers=auth(alice_token))
    assert resp.status_code == 200
    assert resp.json['username'] == 'alice'
    assert resp.json['role'] == 'user'


def test_get_profile_requires_auth(client):
    resp = client.get('/api/users/profile')
    assert resp.status_code == 401


def test_update_email(client, alice_token):
    resp = client.put('/api/users/profile', json={'email': 'alice_new@corp.internal'}, headers=auth(alice_token))
    assert resp.status_code == 200

    profile = client.get('/api/users/profile', headers=auth(alice_token))
    assert profile.json['email'] == 'alice_new@corp.internal'


def test_admin_can_list_users(client, admin_token):
    resp = client.get('/api/users/admin/users', headers=auth(admin_token))
    assert resp.status_code == 200
    assert isinstance(resp.json, list)
    usernames = [u['username'] for u in resp.json]
    assert 'alice' in usernames


def test_non_admin_cannot_list_users(client, alice_token):
    resp = client.get('/api/users/admin/users', headers=auth(alice_token))
    assert resp.status_code == 403


def test_admin_set_role(client, admin_token, bob_token):
    # Get bob's id
    users = client.get('/api/users/admin/users', headers=auth(admin_token)).json
    bob = next(u for u in users if u['username'] == 'bob')

    resp = client.put(
        f'/api/users/admin/users/{bob["id"]}/role',
        json={'role': 'user'},
        headers=auth(admin_token)
    )
    assert resp.status_code == 200
