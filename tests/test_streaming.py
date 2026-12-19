def test_create_session(client, headers):

    response = client.post(
        "/sessions",
        headers=headers
    )

    assert response.status_code == 200

    assert "session_id" in response.json()


def test_streaming_chat(client, headers):

    session = client.post(
        "/sessions",
        headers=headers
    ).json()

    session_id = session["session_id"]

    response = client.post(
        f"/sessions/{session_id}/chat",
        headers=headers,
        json={
            "message": "Hello AI"
        }
    )

    assert response.status_code == 200

    assert "Assistant response: Hello AI" in response.text


def test_user_and_assistant_messages_saved(client, headers):

    session = client.post(
        "/sessions",
        headers=headers
    ).json()

    session_id = session["session_id"]

    client.post(
        f"/sessions/{session_id}/chat",
        headers=headers,
        json={
            "message": "Explain Python"
        }
    )

    response = client.get(
        f"/sessions/{session_id}/messages",
        headers=headers
    )

    data = response.json()

    assert len(data["messages"]) == 2

    assert data["messages"][0]["role"] == "user"

    assert data["messages"][1]["role"] == "assistant"


def test_invalid_api_key(client):

    response = client.post(
        "/sessions",
        headers={
            "X-API-Key": "wrong-key"
        }
    )

    assert response.status_code == 401