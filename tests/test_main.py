import pytest
from fastapi.testclient import TestClient

import main
from main import app

client = TestClient(app)

VALID_EMPLOYEE = {
    "name": "Alice Smith",
    "email": "alice@example.com",
    "department": "Engineering",
    "role": "Software Engineer",
}


@pytest.fixture(autouse=True)
def reset_store():
    main.employees.clear()
    main._next_id = 1
    yield


def create_employee(**overrides):
    return client.post("/employees", json={**VALID_EMPLOYEE, **overrides})


def test_create_employee_returns_201_and_body():
    response = create_employee()
    assert response.status_code == 201
    body = response.json()
    assert body["id"] == 1
    assert body["name"] == VALID_EMPLOYEE["name"]
    assert body["email"] == VALID_EMPLOYEE["email"]


def test_create_employee_assigns_incrementing_ids():
    first = create_employee().json()
    second = create_employee(name="Bob Jones").json()
    assert second["id"] == first["id"] + 1


def test_create_employee_rejects_invalid_email():
    response = create_employee(email="not-an-email")
    assert response.status_code == 422


def test_create_employee_rejects_missing_fields():
    response = client.post("/employees", json={"name": "Alice"})
    assert response.status_code == 422


def test_list_employees_returns_all():
    create_employee()
    create_employee(name="Bob Jones", email="bob@example.com")
    response = client.get("/employees")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_employee_returns_details():
    created = create_employee().json()
    response = client.get(f"/employees/{created['id']}")
    assert response.status_code == 200
    assert response.json() == created


def test_get_employee_not_found():
    assert client.get("/employees/999").status_code == 404


def test_put_employee_replaces_all_fields():
    created = create_employee().json()
    new_data = {
        "name": "Alice Cooper",
        "email": "acooper@example.com",
        "department": "Product",
        "role": "Manager",
    }
    response = client.put(f"/employees/{created['id']}", json=new_data)
    assert response.status_code == 200
    assert response.json() == {"id": created["id"], **new_data}


def test_put_employee_not_found():
    assert client.put("/employees/999", json=VALID_EMPLOYEE).status_code == 404


def test_patch_employee_updates_partial_fields():
    created = create_employee().json()
    response = client.patch(
        f"/employees/{created['id']}", json={"department": "Data"}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["department"] == "Data"
    assert body["name"] == created["name"]


def test_patch_employee_not_found():
    assert client.patch("/employees/999", json={"name": "X"}).status_code == 404


def test_delete_employee_returns_204():
    created = create_employee().json()
    assert client.delete(f"/employees/{created['id']}").status_code == 204
    assert client.get(f"/employees/{created['id']}").status_code == 404


def test_delete_employee_not_found():
    assert client.delete("/employees/999").status_code == 404
