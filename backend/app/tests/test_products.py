"""Tests for tenant product and category management."""
import pytest
from app.tests.conftest import mock_token, make_token_payload
from app.models import Product, Category


class TestProductManagement:

    def test_create_product_as_tenant(self, client, tenant_token, sample_tenant):
        with mock_token(tenant_token):
            response = client.post(
                f"/{sample_tenant.name}/products",
                json={"name": "Sneaker X", "price": 99.99, "available_quantity": 50},
                headers={"Authorization": "Bearer fake-token"},
            )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Sneaker X"
        assert data["price"] == 99.99
        assert data["available_quantity"] == 50

    def test_create_product_as_admin(self, client, admin_token, sample_tenant):
        with mock_token(admin_token):
            response = client.post(
                f"/{sample_tenant.name}/products",
                json={"name": "Admin Product", "price": 10.0, "available_quantity": 5},
                headers={"Authorization": "Bearer fake-token"},
            )
        assert response.status_code == 201

    def test_create_product_wrong_tenant_forbidden(self, client, sample_tenant):
        """A tenant user from brand-b cannot create products for brand-a."""
        wrong_tenant_token = make_token_payload(roles=["tenant"], tenant="brand-b")
        with mock_token(wrong_tenant_token):
            response = client.post(
                f"/{sample_tenant.name}/products",
                json={"name": "Sneaker X", "price": 99.99, "available_quantity": 10},
                headers={"Authorization": "Bearer fake-token"},
            )
        assert response.status_code == 403

    def test_list_products_with_search(self, client, user_token, sample_tenant, db):
        db.add(Product(name="Nike Air Max", price=120.0, available_quantity=10, tenant_id=sample_tenant.id))
        db.add(Product(name="Nike React", price=110.0, available_quantity=5, tenant_id=sample_tenant.id))
        db.add(Product(name="Adidas Ultra", price=130.0, available_quantity=8, tenant_id=sample_tenant.id))
        db.commit()

        with mock_token(user_token):
            response = client.get(
                f"/{sample_tenant.name}/products?search=Nike",
                headers={"Authorization": "Bearer fake-token"},
            )
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2
        names = [p["name"] for p in data["items"]]
        assert all("Nike" in n for n in names)

    def test_list_products_with_category_filter(self, client, user_token, sample_tenant, db):
        cat = Category(name="Shoes", slug="shoes", tenant_id=sample_tenant.id)
        db.add(cat)
        db.flush()
        db.add(Product(name="Air Max", price=100.0, available_quantity=10, tenant_id=sample_tenant.id, category_id=cat.id))
        db.add(Product(name="T-Shirt", price=30.0, available_quantity=20, tenant_id=sample_tenant.id))
        db.commit()

        with mock_token(user_token):
            response = client.get(
                f"/{sample_tenant.name}/products?category_id={cat.id}",
                headers={"Authorization": "Bearer fake-token"},
            )
        assert response.status_code == 200
        assert response.json()["total"] == 1

    def test_update_product_quantity(self, client, tenant_token, sample_tenant, db):
        product = Product(name="Test Product", price=50.0, available_quantity=10, tenant_id=sample_tenant.id)
        db.add(product)
        db.commit()

        with mock_token(tenant_token):
            response = client.put(
                f"/{sample_tenant.name}/products/{product.id}/quantity",
                json={"available_quantity": 25},
                headers={"Authorization": "Bearer fake-token"},
            )
        assert response.status_code == 200
        assert response.json()["available_quantity"] == 25

    def test_delete_product(self, client, tenant_token, sample_tenant, db):
        product = Product(name="To Delete", price=10.0, available_quantity=5, tenant_id=sample_tenant.id)
        db.add(product)
        db.commit()

        with mock_token(tenant_token):
            response = client.delete(
                f"/{sample_tenant.name}/products/{product.id}",
                headers={"Authorization": "Bearer fake-token"},
            )
        assert response.status_code == 204

    def test_get_product_not_found(self, client, user_token, sample_tenant):
        with mock_token(user_token):
            response = client.get(
                f"/{sample_tenant.name}/products/nonexistent-id",
                headers={"Authorization": "Bearer fake-token"},
            )
        assert response.status_code == 404


class TestCategoryManagement:

    def test_create_and_list_categories(self, client, tenant_token, sample_tenant):
        with mock_token(tenant_token):
            create_resp = client.post(
                f"/{sample_tenant.name}/categories",
                json={"name": "Footwear", "slug": "footwear"},
                headers={"Authorization": "Bearer fake-token"},
            )
            assert create_resp.status_code == 201

            list_resp = client.get(
                f"/{sample_tenant.name}/categories",
                headers={"Authorization": "Bearer fake-token"},
            )
        assert list_resp.status_code == 200
        assert len(list_resp.json()) == 1
        assert list_resp.json()[0]["slug"] == "footwear"

    def test_duplicate_category_slug_rejected(self, client, tenant_token, sample_tenant, db):
        db.add(Category(name="Footwear", slug="footwear", tenant_id=sample_tenant.id))
        db.commit()

        with mock_token(tenant_token):
            response = client.post(
                f"/{sample_tenant.name}/categories",
                json={"name": "Footwear Duplicate", "slug": "footwear"},
                headers={"Authorization": "Bearer fake-token"},
            )
        assert response.status_code == 409