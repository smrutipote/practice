import pytest
from coding import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_book_room_success(client):
    response = client.post('/bookings', json={"roomNumber": 101})
    assert response.status_code == 200
    assert response.json["success"] == True

def test_book_room_duplicate(client):
    client.post('/bookings', json={"roomNumber": 202})
    response = client.post('/bookings', json={"roomNumber": 202})
    assert response.status_code == 400
    assert response.json["success"] == False

def test_book_room_missing_number(client):
    response = client.post('/bookings', json={})
    assert response.status_code == 400

def test_book_room_invalid_type(client):
    response = client.post('/bookings', json={"roomNumber": "abc"})
    assert response.status_code == 400

def test_book_room_negative_number(client):
    response = client.post('/bookings', json={"roomNumber": -1})
    assert response.status_code == 400