"""Tests for admin user management endpoints."""
import pytest
from app.tests.conftest import mock_token
from app.models import User, RoleEnum


class TestUserManagement:

    def test_create_user_as_admin(self, client, admin_token):
        with mock_token(admin_token):
            response = client.post(
                "/admin/users",
                json={
                    "keycloak_id": "kc-new-user",
                    "username": "newuser",
                    "email": "newuser@test.com",
                    "role": "user",
                },
                headers={"Authorization": "Bearer fake-token"},
            )
        assert response.status_code == 201
        data = response.json()
        assert data["username"] == "newuser"
        assert data["role"] == "user"

    def test_duplicate_username_rejected(self, client, admin_token, sample_user):
        with mock_token(admin_token):
            response = client.post(
                "/admin/users",
                json={
                    "keycloak_id": "different-kc-id",
                    "username": sample_user.username,  # Duplicate
                    "email": "other@test.com",
                    "role": "user",
                },
                headers={"Authorization": "Bearer fake-token"},
            )
        assert response.status_code == 409

    def test_update_user_role(self, client, admin_token, sample_user):
        with mock_token(admin_token):
            response = client.patch(
                f"/admin/users/{sample_user.id}",
                json={"role": "tenant"},
                headers={"Authorization": "Bearer fake-token"},
            )
        assert response.status_code == 200
        assert response.json()["role"] == "tenant"

    def test_assign_user_to_tenant(self, client, admin_token, sample_user, sample_tenant):
        with mock_token(admin_token):
            response = client.patch(
                f"/admin/users/{sample_user.id}",
                json={"tenant_id": sample_tenant.id},
                headers={"Authorization": "Bearer fake-token"},
            )
        assert response.status_code == 200
        assert response.json()["tenant_id"] == sample_tenant.id

    def test_list_users(self, client, admin_token, sample_user):
        with mock_token(admin_token):
            response = client.get("/admin/users", headers={"Authorization": "Bearer fake-token"})
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1

    def test_list_users_non_admin_forbidden(self, client, user_token):
        with mock_token(user_token):
            response = client.get("/admin/users", headers={"Authorization": "Bearer fake-token"})
        assert response.status_code == 403

    def test_delete_user(self, client, admin_token, sample_user):
        with mock_token(admin_token):
            response = client.delete(
                f"/admin/users/{sample_user.id}",
                headers={"Authorization": "Bearer fake-token"},
            )
        assert response.status_code == 204

    def test_get_current_user_profile(self, client, user_token):
        with mock_token(user_token):
            response = client.get("/auth/me", headers={"Authorization": "Bearer fake-token"})
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "shopper"