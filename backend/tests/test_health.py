from backend.extensions import db
from backend.models import User


def test_health_endpoint(client):
    response = client.get('/health')
    assert response.status_code == 200
    data = response.get_json()
    assert data['status'] == 'ok'


def test_user_registration_and_login(client):
    register_payload = {
        'email': 'user@example.com',
        'password': 'securepass123',
        'full_name': 'Test User',
        'preferred_language': 'en'
    }
    response = client.post('/api/auth/register', json=register_payload)
    assert response.status_code == 201
    data = response.get_json()
    assert 'access_token' in data and 'refresh_token' in data

    login_payload = {'email': 'user@example.com', 'password': 'securepass123'}
    login_response = client.post('/api/auth/login', json=login_payload)
    assert login_response.status_code == 200
    tokens = login_response.get_json()
    assert tokens['user']['email'] == 'user@example.com'
