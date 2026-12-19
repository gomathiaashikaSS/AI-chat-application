def test_two_sessions_are_isolated(client, headers):

    # Create first session

    session1 = client.post(
        "/sessions",
        headers=headers
    ).json()

    # Create second session

    session2 = client.post(
        "/sessions",
        headers=headers
    ).json()

    id1 = session1["session_id"]

    id2 = session2["session_id"]

    # Send message to first session

    client.post(
        f"/sessions/{id1}/chat",
        headers=headers,
        json={
            "message": "I am session one"
        }
    )

    # Send message to second session

    client.post(
        f"/sessions/{id2}/chat",
        headers=headers,
        json={
            "message": "I am session two"
        }
    )

    # Retrieve first session

    response1 = client.get(
        f"/sessions/{id1}/messages",
        headers=headers
    )

    # Retrieve second session

    response2 = client.get(
        f"/sessions/{id2}/messages",
        headers=headers
    )

    messages1 = response1.json()["messages"]

    messages2 = response2.json()["messages"]

    assert len(messages1) == 2

    assert len(messages2) == 2

    assert "session one" in messages1[0]["content"]

    assert "session two" in messages2[0]["content"]

    assert "session two" not in str(messages1)

    assert "session one" not in str(messages2)