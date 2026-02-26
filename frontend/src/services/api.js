/**
 * API service layer - all backend API calls centralized here.
 */
import apiClient from './apiClient'

// ─── Products ────────────────────────────────────────────────────────────────

export const productApi = {
  list: (tenantName, params = {}) =>
    apiClient.get(`/${tenantName}/products`, { params }),

  get: (tenantName, productId) =>
    apiClient.get(`/${tenantName}/products/${productId}`),

  create: (tenantName, data) =>
    apiClient.post(`/${tenantName}/products`, data),

  update: (tenantName, productId, data) =>
    apiClient.patch(`/${tenantName}/products/${productId}`, data),

  updateQuantity: (tenantName, productId, quantity) =>
    apiClient.put(`/${tenantName}/products/${productId}/quantity`, { available_quantity: quantity }),

  delete: (tenantName, productId) =>
    apiClient.delete(`/${tenantName}/products/${productId}`),
}

// ─── Categories ───────────────────────────────────────────────────────────────

export const categoryApi = {
  list: (tenantName) => apiClient.get(`/${tenantName}/categories`),
  create: (tenantName, data) => apiClient.post(`/${tenantName}/categories`, data),
  delete: (tenantName, categoryId) => apiClient.delete(`/${tenantName}/categories/${categoryId}`),
}

// ─── Orders ───────────────────────────────────────────────────────────────────

export const orderApi = {
  create: (data) => apiClient.post('/orders', data),
  list: (params = {}) => apiClient.get('/orders', { params }),
  get: (orderId) => apiClient.get(`/orders/${orderId}`),
}

// ─── Favourites ───────────────────────────────────────────────────────────────

export const favouriteApi = {
  toggle: (productId) => apiClient.post(`/favourites/${productId}`),
  list: (params = {}) => apiClient.get('/favourites', { params }),
}

// ─── Admin ────────────────────────────────────────────────────────────────────

export const tenantApi = {
  list: (params = {}) => apiClient.get('/admin/tenants', { params }),
  get: (name) => apiClient.get(`/admin/tenants/${name}`),
  create: (data) => apiClient.post('/admin/tenants', data),
  update: (name, data) => apiClient.patch(`/admin/tenants/${name}`, data),
  delete: (name) => apiClient.delete(`/admin/tenants/${name}`),
}

export const userApi = {
  list: (params = {}) => apiClient.get('/admin/users', { params }),
  get: (id) => apiClient.get(`/admin/users/${id}`),
  update: (id, data) => apiClient.patch(`/admin/users/${id}`, data),
  delete: (id) => apiClient.delete(`/admin/users/${id}`),
}

export const authApi = {
  me: () => apiClient.get('/auth/me'),
}