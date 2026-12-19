import hashlib

from datetime import datetime, timedelta, timezone

from app.models import Message


def test_twenty_first_message_rate_limit(
    client,
    headers,
    db_session
):

    session = client.post(
        "/sessions",
        headers=headers
    ).json()

    session_id = session["session_id"]

    api_key_hash = hashlib.sha256(
        b"task2-secret-key"
    ).hexdigest()

    now = datetime.now(timezone.utc).replace(tzinfo=None)

    # Insert 20 user messages within the last hour

    for i in range(20):

        message = Message(
            session_id=session_id,
            api_key_hash=api_key_hash,
            role="user",
            content=f"Message {i + 1}",
            tokens=2,
            created_at=now - timedelta(minutes=10)
        )

        db_session.add(message)

    db_session.commit()

    # Attempt the 21st message

    response = client.post(
        f"/sessions/{session_id}/chat",
        headers=headers,
        json={
            "message": "This is message number 21"
        }
    )

    assert response.status_code == 429

    assert response.json() == {
        "detail": "Rate limit exceeded"
    }

    assert "Retry-After" in response.headers