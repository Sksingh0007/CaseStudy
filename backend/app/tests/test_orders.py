"""Tests for order creation, history, and favourite products."""
import pytest
from app.tests.conftest import mock_token
from app.models import Product, Order, OrderItem, User, RoleEnum


class TestOrders:

    def setup_product(self, db, sample_tenant, name="Widget", price=25.0, qty=10):
        p = Product(name=name, price=price, available_quantity=qty, tenant_id=sample_tenant.id)
        db.add(p)
        db.commit()
        db.refresh(p)
        return p

    def test_create_order_success(self, client, user_token, sample_tenant, db):
        product = self.setup_product(db, sample_tenant)

        with mock_token(user_token):
            response = client.post(
                "/orders",
                json={"items": [{"product_id": product.id, "quantity": 3}]},
                headers={"Authorization": "Bearer fake-token"},
            )
        assert response.status_code == 201
        data = response.json()
        assert data["total_quantity"] == 3
        assert data["total_amount"] == 75.0
        assert data["status"] == "confirmed"
        assert len(data["items"]) == 1

    def test_create_order_reduces_stock(self, client, user_token, sample_tenant, db):
        product = self.setup_product(db, sample_tenant, qty=10)

        with mock_token(user_token):
            client.post(
                "/orders",
                json={"items": [{"product_id": product.id, "quantity": 4}]},
                headers={"Authorization": "Bearer fake-token"},
            )
        db.refresh(product)
        assert product.available_quantity == 6

    def test_create_order_exceeds_stock(self, client, user_token, sample_tenant, db):
        product = self.setup_product(db, sample_tenant, qty=5)

        with mock_token(user_token):
            response = client.post(
                "/orders",
                json={"items": [{"product_id": product.id, "quantity": 10}]},
                headers={"Authorization": "Bearer fake-token"},
            )
        assert response.status_code == 400
        assert "Insufficient stock" in response.json()["detail"]

    def test_create_order_product_not_found(self, client, user_token):
        with mock_token(user_token):
            response = client.post(
                "/orders",
                json={"items": [{"product_id": "nonexistent-id", "quantity": 1}]},
                headers={"Authorization": "Bearer fake-token"},
            )
        assert response.status_code == 404

    def test_create_order_multiple_items(self, client, user_token, sample_tenant, db):
        p1 = self.setup_product(db, sample_tenant, "Product A", price=10.0, qty=10)
        p2 = self.setup_product(db, sample_tenant, "Product B", price=20.0, qty=10)

        with mock_token(user_token):
            response = client.post(
                "/orders",
                json={"items": [
                    {"product_id": p1.id, "quantity": 2},
                    {"product_id": p2.id, "quantity": 3},
                ]},
                headers={"Authorization": "Bearer fake-token"},
            )
        assert response.status_code == 201
        data = response.json()
        assert data["total_quantity"] == 5
        assert data["total_amount"] == 80.0  # 2*10 + 3*20

    def test_get_order_history(self, client, user_token, sample_tenant, db):
        product = self.setup_product(db, sample_tenant)
        # Create a user and order directly
        user = User(keycloak_id="user-kc", username="shopper", email="shopper@test.com", role=RoleEnum.USER)
        db.add(user)
        db.flush()
        order = Order(user_id=user.id, total_quantity=2, total_amount=50.0, status="confirmed")
        db.add(order)
        db.flush()
        db.add(OrderItem(order_id=order.id, product_id=product.id, quantity=2, unit_price=25.0, subtotal=50.0))
        db.commit()

        with mock_token(user_token):
            response = client.get("/orders", headers={"Authorization": "Bearer fake-token"})
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1

    def test_order_history_pagination(self, client, user_token, db):
        user = User(keycloak_id="user-kc", username="shopper", email="shopper@test.com", role=RoleEnum.USER)
        db.add(user)
        db.flush()
        for _ in range(5):
            db.add(Order(user_id=user.id, total_quantity=1, total_amount=10.0, status="confirmed"))
        db.commit()

        with mock_token(user_token):
            response = client.get("/orders?page=1&page_size=3", headers={"Authorization": "Bearer fake-token"})
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 5
        assert len(data["items"]) == 3


class TestFavourites:

    def test_mark_favourite(self, client, user_token, sample_tenant, db):
        product = Product(name="Fav Product", price=50.0, available_quantity=5, tenant_id=sample_tenant.id)
        db.add(product)
        db.commit()

        with mock_token(user_token):
            response = client.post(
                f"/favourites/{product.id}",
                headers={"Authorization": "Bearer fake-token"},
            )
        assert response.status_code == 200
        assert response.json()["action"] == "marked"

    def test_unmark_favourite(self, client, user_token, sample_tenant, db):
        product = Product(name="Fav Product", price=50.0, available_quantity=5, tenant_id=sample_tenant.id)
        db.add(product)
        db.commit()

        with mock_token(user_token):
            # Mark
            client.post(f"/favourites/{product.id}", headers={"Authorization": "Bearer fake-token"})
            # Unmark (toggle)
            response = client.post(f"/favourites/{product.id}", headers={"Authorization": "Bearer fake-token"})
        assert response.status_code == 200
        assert response.json()["action"] == "unmarked"

    def test_list_favourites(self, client, user_token, sample_tenant, db):
        user = User(keycloak_id="user-kc", username="shopper", email="shopper@test.com", role=RoleEnum.USER)
        db.add(user)
        db.flush()
        for i in range(3):
            p = Product(name=f"Product {i}", price=10.0, available_quantity=5, tenant_id=sample_tenant.id)
            db.add(p)
        db.commit()

        products = db.query(Product).all()
        with mock_token(user_token):
            for p in products:
                client.post(f"/favourites/{p.id}", headers={"Authorization": "Bearer fake-token"})
            response = client.get("/favourites", headers={"Authorization": "Bearer fake-token"})
        assert response.status_code == 200
        assert response.json()["total"] == 3

    def test_favourite_nonexistent_product(self, client, user_token):
        with mock_token(user_token):
            response = client.post("/favourites/nonexistent", headers={"Authorization": "Bearer fake-token"})
        assert response.status_code == 404