/**
 * Tenant dashboard - manage products and inventory for a specific brand.
 * Accessible by tenant users for their own brand, or admins for any brand.
 */
import React, { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { productApi, categoryApi } from '../services/api'
import { useAuth } from '../context/AuthContext'
import {
  Button, Card, Input, ErrorAlert, SuccessAlert, Spinner,
  Modal, Badge, Pagination
} from '../components/ui'

export default function TenantManagePage() {
  const { tenantName } = useParams()
  const { user, isAdmin } = useAuth()
  const navigate = useNavigate()

  const [products, setProducts] = useState([])
  const [categories, setCategories] = useState([])
  const [meta, setMeta] = useState({ total: 0, page: 1, page_size: 20 })
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [success, setSuccess] = useState(null)

  // Product form modal
  const [showProductModal, setShowProductModal] = useState(false)
  const [editingProduct, setEditingProduct] = useState(null)
  const [productForm, setProductForm] = useState({
    name: '', price: '', available_quantity: '', description: '', category_id: ''
  })
  const [saving, setSaving] = useState(false)

  // Quantity edit modal
  const [quantityModal, setQuantityModal] = useState(null)
  const [newQuantity, setNewQuantity] = useState('')

  // Guard: only tenant's own domain or admin
  useEffect(() => {
    if (!isAdmin() && user?.tenant !== tenantName) {
      navigate('/')
    }
  }, [tenantName, user])

  const loadData = async (page = 1) => {
    setLoading(true)
    try {
      const [prodRes, catRes] = await Promise.all([
        productApi.list(tenantName, { page, page_size: 20 }),
        categoryApi.list(tenantName),
      ])
      setProducts(prodRes.data.items)
      setMeta({ total: prodRes.data.total, page: prodRes.data.page, page_size: prodRes.data.page_size })
      setCategories(catRes.data)
    } catch {
      setError('Failed to load data')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { loadData() }, [tenantName])

  const openCreateProduct = () => {
    setEditingProduct(null)
    setProductForm({ name: '', price: '', available_quantity: '', description: '', category_id: '' })
    setShowProductModal(true)
  }

  const openEditProduct = (product) => {
    setEditingProduct(product)
    setProductForm({
      name: product.name,
      price: String(product.price),
      available_quantity: String(product.available_quantity),
      description: product.description || '',
      category_id: product.category_id || '',
    })
    setShowProductModal(true)
  }

  const handleSaveProduct = async (e) => {
    e.preventDefault()
    setSaving(true)
    setError(null)
    try {
      const payload = {
        name: productForm.name,
        price: parseFloat(productForm.price),
        available_quantity: parseInt(productForm.available_quantity),
        description: productForm.description || null,
        category_id: productForm.category_id || null,
      }
      if (editingProduct) {
        await productApi.update(tenantName, editingProduct.id, payload)
        setSuccess('Product updated')
      } else {
        await productApi.create(tenantName, payload)
        setSuccess('Product created')
      }
      setShowProductModal(false)
      loadData(meta.page)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to save product')
    } finally {
      setSaving(false)
    }
  }

  const handleDeleteProduct = async (productId) => {
    if (!window.confirm('Delete this product?')) return
    try {
      await productApi.delete(tenantName, productId)
      setSuccess('Product deleted')
      loadData(meta.page)
    } catch {
      setError('Failed to delete product')
    }
  }

  const handleUpdateQuantity = async () => {
    try {
      await productApi.updateQuantity(tenantName, quantityModal.id, parseInt(newQuantity))
      setSuccess('Quantity updated')
      setQuantityModal(null)
      loadData(meta.page)
    } catch {
      setError('Failed to update quantity')
    }
  }

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Manage Store</h1>
          <p className="text-gray-500 text-sm capitalize">{tenantName}</p>
        </div>
        <Button onClick={openCreateProduct}>+ Add Product</Button>
      </div>

      {error && <ErrorAlert message={error} />}
      {success && <SuccessAlert message={success} />}

      {loading ? (
        <Spinner size="lg" />
      ) : (
        <>
          <Card className="overflow-hidden">
            <table className="w-full text-sm">
              <thead className="bg-gray-50 border-b">
                <tr>
                  {['Product', 'Category', 'Price', 'Qty', 'Status', 'Actions'].map((h) => (
                    <th key={h} className="text-left px-4 py-3 text-gray-600 font-medium">{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {products.length === 0 ? (
                  <tr><td colSpan={6} className="text-center py-8 text-gray-400">No products yet</td></tr>
                ) : products.map((p) => (
                  <tr key={p.id} className="hover:bg-gray-50">
                    <td className="px-4 py-3">
                      <p className="font-medium text-gray-900">{p.name}</p>
                      <p className="text-xs text-gray-400 truncate max-w-xs">{p.description}</p>
                    </td>
                    <td className="px-4 py-3 text-gray-600">
                      {categories.find(c => c.id === p.category_id)?.name || '—'}
                    </td>
                    <td className="px-4 py-3 font-semibold text-blue-600">${p.price.toFixed(2)}</td>
                    <td className="px-4 py-3">
                      <button
                        onClick={() => { setQuantityModal(p); setNewQuantity(String(p.available_quantity)) }}
                        className="text-gray-900 hover:text-blue-600 font-medium underline decoration-dotted"
                      >
                        {p.available_quantity}
                      </button>
                    </td>
                    <td className="px-4 py-3">
                      <Badge color={p.is_active ? 'green' : 'red'}>
                        {p.is_active ? 'Active' : 'Inactive'}
                      </Badge>
                    </td>
                    <td className="px-4 py-3">
                      <div className="flex gap-2">
                        <Button size="sm" variant="outline" onClick={() => openEditProduct(p)}>Edit</Button>
                        <Button size="sm" variant="danger" onClick={() => handleDeleteProduct(p.id)}>Delete</Button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </Card>
          <Pagination
            page={meta.page}
            pageSize={meta.page_size}
            total={meta.total}
            onPageChange={loadData}
          />
        </>
      )}

      {/* Product Form Modal */}
      <Modal
        isOpen={showProductModal}
        onClose={() => setShowProductModal(false)}
        title={editingProduct ? 'Edit Product' : 'New Product'}
      >
        <form onSubmit={handleSaveProduct} className="space-y-4">
          <Input
            label="Name"
            value={productForm.name}
            onChange={(e) => setProductForm({ ...productForm, name: e.target.value })}
            required
          />
          <div className="grid grid-cols-2 gap-3">
            <Input
              label="Price ($)"
              type="number"
              step="0.01"
              min="0"
              value={productForm.price}
              onChange={(e) => setProductForm({ ...productForm, price: e.target.value })}
              required
            />
            <Input
              label="Quantity"
              type="number"
              min="0"
              value={productForm.available_quantity}
              onChange={(e) => setProductForm({ ...productForm, available_quantity: e.target.value })}
              required
            />
          </div>
          <div className="space-y-1">
            <label className="block text-sm font-medium text-gray-700">Description</label>
            <textarea
              className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              rows={3}
              value={productForm.description}
              onChange={(e) => setProductForm({ ...productForm, description: e.target.value })}
            />
          </div>
          <div className="space-y-1">
            <label className="block text-sm font-medium text-gray-700">Category</label>
            <select
              className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              value={productForm.category_id}
              onChange={(e) => setProductForm({ ...productForm, category_id: e.target.value })}
            >
              <option value="">No Category</option>
              {categories.map((c) => (
                <option key={c.id} value={c.id}>{c.name}</option>
              ))}
            </select>
          </div>
          <div className="flex gap-3 pt-2">
            <Button type="button" variant="secondary" className="flex-1" onClick={() => setShowProductModal(false)}>
              Cancel
            </Button>
            <Button type="submit" className="flex-1" disabled={saving}>
              {saving ? 'Saving...' : 'Save'}
            </Button>
          </div>
        </form>
      </Modal>

      {/* Quantity Edit Modal */}
      <Modal
        isOpen={!!quantityModal}
        onClose={() => setQuantityModal(null)}
        title={`Update Quantity: ${quantityModal?.name}`}
      >
        <div className="space-y-4">
          <Input
            label="New Quantity"
            type="number"
            min="0"
            value={newQuantity}
            onChange={(e) => setNewQuantity(e.target.value)}
          />
          <div className="flex gap-3">
            <Button variant="secondary" className="flex-1" onClick={() => setQuantityModal(null)}>Cancel</Button>
            <Button className="flex-1" onClick={handleUpdateQuantity}>Update</Button>
          </div>
        </div>
      </Modal>
    </div>
  )
}