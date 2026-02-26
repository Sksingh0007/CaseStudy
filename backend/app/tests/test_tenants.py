"""Tests for admin tenant management endpoints."""
import pytest
from app.tests.conftest import mock_token


class TestTenantManagement:

    def test_create_tenant_as_admin(self, client, admin_token):
        with mock_token(admin_token):
            response = client.post(
                "/admin/tenants",
                json={"name": "new-brand", "display_name": "New Brand", "description": "A new brand"},
                headers={"Authorization": "Bearer fake-token"},
            )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "new-brand"
        assert data["display_name"] == "New Brand"
        assert data["is_active"] is True

    def test_create_tenant_duplicate_name(self, client, admin_token, sample_tenant):
        with mock_token(admin_token):
            response = client.post(
                "/admin/tenants",
                json={"name": "brand-a", "display_name": "Duplicate"},
                headers={"Authorization": "Bearer fake-token"},
            )
        assert response.status_code == 409

    def test_create_tenant_invalid_name(self, client, admin_token):
        with mock_token(admin_token):
            response = client.post(
                "/admin/tenants",
                json={"name": "INVALID NAME!", "display_name": "Test"},
                headers={"Authorization": "Bearer fake-token"},
            )
        assert response.status_code == 422

    def test_create_tenant_as_non_admin_forbidden(self, client, user_token):
        with mock_token(user_token):
            response = client.post(
                "/admin/tenants",
                json={"name": "new-brand", "display_name": "New Brand"},
                headers={"Authorization": "Bearer fake-token"},
            )
        assert response.status_code == 403

    def test_list_tenants(self, client, admin_token, sample_tenant):
        with mock_token(admin_token):
            response = client.get("/admin/tenants", headers={"Authorization": "Bearer fake-token"})
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert len(data["items"]) == 1

    def test_update_tenant(self, client, admin_token, sample_tenant):
        with mock_token(admin_token):
            response = client.patch(
                f"/admin/tenants/{sample_tenant.name}",
                json={"display_name": "Updated Brand A"},
                headers={"Authorization": "Bearer fake-token"},
            )
        assert response.status_code == 200
        assert response.json()["display_name"] == "Updated Brand A"

    def test_delete_tenant(self, client, admin_token, sample_tenant):
        with mock_token(admin_token):
            response = client.delete(
                f"/admin/tenants/{sample_tenant.name}",
                headers={"Authorization": "Bearer fake-token"},
            )
        assert response.status_code == 204

    def test_get_nonexistent_tenant(self, client, admin_token):
        with mock_token(admin_token):
            response = client.get("/admin/tenants/does-not-exist", headers={"Authorization": "Bearer fake-token"})
        assert response.status_code == 404

    def test_tenant_pagination(self, client, admin_token, db):
        from app.models import Tenant
        for i in range(5):
            db.add(Tenant(name=f"brand-{i}", display_name=f"Brand {i}"))
        db.commit()

        with mock_token(admin_token):
            response = client.get(
                "/admin/tenants?page=1&page_size=3",
                headers={"Authorization": "Bearer fake-token"}
            )
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 5
        assert len(data["items"]) == 3