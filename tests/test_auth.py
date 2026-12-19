
def test_valid_api_key(client, headers):
    response = client.post(
        "/sessions",
        headers=headers
    )

    assert response.status_code == 200
    assert "session_id" in response.json()


def test_invalid_api_key(client):
    response = client.post(
        "/sessions",
        headers={"X-API-Key": "wrong-key"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid API key"


def test_missing_api_key(client):
    response = client.post("/sessions")

    assert response.status_code == 422
