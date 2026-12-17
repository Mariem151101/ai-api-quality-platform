
import pytest
from fastapi.testclient import TestClient
from app.main import app, items

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_items():
    items.clear()


def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_create_item_successfully():
    payload = {
        "name": "Laptop",
        "price": 1200
    }

    response = client.post("/items", json=payload)

    assert response.status_code == 201
    assert response.json()["name"] == "Laptop"
    assert response.json()["price"] == 1200


def test_create_item_with_invalid_price():
    payload = {
        "name": "Laptop",
        "price": -100
    }

    response = client.post("/items", json=payload)

    assert response.status_code == 422


def test_create_item_with_invalid_name():
    payload = {
        "name": "A",
        "price": 100
    }

    response = client.post("/items", json=payload)

    assert response.status_code == 422


def test_get_nonexistent_item():
    response = client.get("/items/999")

    assert response.status_code == 404



def test_create_item_with_zero_price():
    payload = {"name": "Laptop", "price": 0}

    response = client.post("/items", json=payload)

    assert response.status_code == 422


def test_create_item_with_missing_name():
    payload = {"price": 1200}

    response = client.post("/items", json=payload)

    assert response.status_code == 422


def test_create_item_with_missing_price():
    payload = {"name": "Laptop"}

    response = client.post("/items", json=payload)

    assert response.status_code == 422



@pytest.mark.parametrize("price", [-100, 0, -1, -0.5])
def test_create_item_with_invalid_price(price):
    payload = {"name": "Laptop", "price": price}

    response = client.post("/items", json=payload)

    assert response.status_code == 422


def test_create_then_get_item():
    # 1. L'utilisateur crée un produit
    payload = {"name": "Phone", "price": 800}

    create_response = client.post("/items", json=payload)

    # 2. Vérifier que le produit a été créé
    assert create_response.status_code == 201

    # 3. Récupérer l'identifiant généré
    item_id = create_response.json()["id"]

    # 4. L'utilisateur récupère le même produit
    get_response = client.get(f"/items/{item_id}")

    # 5. Vérifier le résultat
    assert get_response.status_code == 200
    assert get_response.json()["id"] == item_id
    assert get_response.json()["name"] == "Phone"
    assert get_response.json()["price"] == 800



def test_update_item_successfully():
    # Créer un produit
    create_response = client.post(
        "/items",
        json={"name": "Laptop", "price": 1200}
    )

    item_id = create_response.json()["id"]

    # Modifier le produit
    update_response = client.put(
        f"/items/{item_id}",
        json={"name": "Gaming Laptop", "price": 1800}
    )

    assert update_response.status_code == 200
    assert update_response.json()["name"] == "Gaming Laptop"
    assert update_response.json()["price"] == 1800


def test_update_nonexistent_item():
    response = client.put(
        "/items/999",
        json={"name": "Laptop", "price": 1200}
    )

    assert response.status_code == 404


def test_delete_item_successfully():
    # Créer un produit
    create_response = client.post(
        "/items",
        json={"name": "Phone", "price": 800}
    )

    item_id = create_response.json()["id"]

    # Supprimer le produit
    delete_response = client.delete(f"/items/{item_id}")

    assert delete_response.status_code == 204

    # Vérifier que le produit n'existe plus
    get_response = client.get(f"/items/{item_id}")

    assert get_response.status_code == 404


def test_delete_nonexistent_item():
    response = client.delete("/items/999")

    assert response.status_code == 404


@pytest.mark.parametrize(
    "name",
    ["", "A", " ", "X"]
)
def test_create_item_with_invalid_names(name):
    payload = {"name": name, "price": 100}

    response = client.post("/items", json=payload)

    assert response.status_code == 422


def test_get_item_with_non_numeric_id():
    response = client.get("/items/abc")

    assert response.status_code == 422



@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"name": "Laptop"},
        {"price": 1200},
        {"name": "", "price": 1200},
        {"name": "Laptop", "price": None}
    ]
)
def test_create_item_with_missing_or_invalid_fields(payload):
    response = client.post("/items", json=payload)

    assert response.status_code == 422
