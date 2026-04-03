def test_healthcheck(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_viewer_can_list_transactions(client):
    response = client.get("/api/transactions", headers={"X-User": "viewer_user"})
    body = response.json()

    assert response.status_code == 200
    assert body["total"] == 8
    assert len(body["items"]) == 8


def test_analyst_can_access_summary(client):
    response = client.get("/api/analytics/summary", headers={"X-User": "analyst_user"})
    body = response.json()

    assert response.status_code == 200
    assert body["totals"]["total_income"] == "11400.00"
    assert body["totals"]["total_expenses"] == "1056.35"
    assert body["totals"]["current_balance"] == "10343.65"


def test_viewer_cannot_create_transaction(client):
    payload = {
        "amount": "99.99",
        "type": "expense",
        "category": "Books",
        "transaction_date": "2026-03-20",
        "notes": "Python book",
    }
    response = client.post("/api/transactions", json=payload, headers={"X-User": "viewer_user"})

    assert response.status_code == 403


def test_admin_can_create_update_and_delete_transaction(client):
    payload = {
        "amount": "99.99",
        "type": "expense",
        "category": "Books",
        "transaction_date": "2026-03-20",
        "notes": "Python book",
    }
    create_response = client.post("/api/transactions", json=payload, headers={"X-User": "admin_user"})

    assert create_response.status_code == 201
    transaction_id = create_response.json()["id"]

    update_response = client.put(
        f"/api/transactions/{transaction_id}",
        json={"notes": "Updated note"},
        headers={"X-User": "admin_user"},
    )
    assert update_response.status_code == 200
    assert update_response.json()["notes"] == "Updated note"

    delete_response = client.delete(
        f"/api/transactions/{transaction_id}",
        headers={"X-User": "admin_user"},
    )
    assert delete_response.status_code == 204


def test_filtering_by_type_and_category(client):
    response = client.get(
        "/api/transactions",
        params={"type": "expense", "category": "rent"},
        headers={"X-User": "analyst_user"},
    )
    body = response.json()

    assert response.status_code == 200
    assert body["total"] == 1
    assert body["items"][0]["category"] == "Rent"


def test_invalid_date_range_returns_422(client):
    response = client.get(
        "/api/transactions",
        params={"start_date": "2026-04-01", "end_date": "2026-03-01"},
        headers={"X-User": "analyst_user"},
    )

    assert response.status_code == 422
    assert response.json()["detail"] == "start_date cannot be later than end_date."


def test_missing_user_header_returns_401(client):
    response = client.get("/api/transactions")

    assert response.status_code == 401


def test_admin_can_list_users(client):
    response = client.get("/api/users", headers={"X-User": "admin_user"})

    assert response.status_code == 200
    assert len(response.json()) == 3


def test_admin_can_create_update_and_delete_user(client):
    create_payload = {
        "username": "new_viewer",
        "full_name": "New Viewer",
        "role": "viewer",
    }
    create_response = client.post("/api/users", json=create_payload, headers={"X-User": "admin_user"})

    assert create_response.status_code == 201
    user_id = create_response.json()["id"]

    update_response = client.put(
        f"/api/users/{user_id}",
        json={"full_name": "Updated Viewer", "role": "analyst"},
        headers={"X-User": "admin_user"},
    )
    assert update_response.status_code == 200
    assert update_response.json()["full_name"] == "Updated Viewer"
    assert update_response.json()["role"] == "analyst"

    delete_response = client.delete(f"/api/users/{user_id}", headers={"X-User": "admin_user"})
    assert delete_response.status_code == 204


def test_non_admin_cannot_access_user_management(client):
    response = client.get("/api/users", headers={"X-User": "analyst_user"})

    assert response.status_code == 403


def test_admin_cannot_delete_self(client):
    response = client.delete("/api/users/3", headers={"X-User": "admin_user"})

    assert response.status_code == 400
    assert response.json()["detail"] == "Admin users cannot delete themselves."
