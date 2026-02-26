/**
 * Main store page - lists tenants and their products.
 * Users can browse, search, and filter products.
 */
import React, { useState, useEffect } from 'react'
import { tenantApi, productApi, categoryApi } from '../services/api'
import ProductCard from '../components/ProductCard'
import { Spinner, ErrorAlert, Input, Select, Pagination, Card } from '../components/ui'

export default function StorePage() {
  const [tenants, setTenants] = useState([])
  const [selectedTenant, setSelectedTenant] = useState(null)
  const [categories, setCategories] = useState([])
  const [products, setProducts] = useState([])
  const [meta, setMeta] = useState({ total: 0, page: 1, page_size: 20 })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [search, setSearch] = useState('')
  const [selectedCategory, setSelectedCategory] = useState('')

  // Load tenants on mount
  useEffect(() => {
    tenantApi.list()
      .then((res) => {
        setTenants(res.data.items.filter(t => t.is_active))
        if (res.data.items.length > 0) setSelectedTenant(res.data.items[0])
      })
      .catch(() => setError('Failed to load stores'))
  }, [])

  // Load categories when tenant changes
  useEffect(() => {
    if (!selectedTenant) return
    categoryApi.list(selectedTenant.name)
      .then((res) => setCategories(res.data))
      .catch(() => {})
    setSelectedCategory('')
    setSearch('')
    loadProducts(selectedTenant.name, 1, '', '')
  }, [selectedTenant])

  const loadProducts = async (tenantName, page = 1, searchVal = search, categoryVal = selectedCategory) => {
    if (!tenantName) return
    setLoading(true)
    setError(null)
    try {
      const params = { page, page_size: 20 }
      if (searchVal) params.search = searchVal
      if (categoryVal) params.category_id = categoryVal
      const res = await productApi.list(tenantName, params)
      setProducts(res.data.items)
      setMeta({ total: res.data.total, page: res.data.page, page_size: res.data.page_size })
    } catch {
      setError('Failed to load products')
    } finally {
      setLoading(false)
    }
  }

  const handleSearch = (e) => {
    e.preventDefault()
    if (selectedTenant) loadProducts(selectedTenant.name, 1, search, selectedCategory)
  }

  const categoryOptions = [
    { value: '', label: 'All Categories' },
    ...categories.map((c) => ({ value: c.id, label: c.name })),
  ]

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      {/* Tenant selector tabs */}
      <div className="flex gap-2 mb-6 overflow-x-auto pb-2">
        {tenants.map((t) => (
          <button
            key={t.id}
            onClick={() => setSelectedTenant(t)}
            className={`px-4 py-2 rounded-full text-sm font-medium whitespace-nowrap transition-colors
              ${selectedTenant?.id === t.id
                ? 'bg-blue-600 text-white'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'}`}
          >
            {t.display_name}
          </button>
        ))}
      </div>

      {selectedTenant && (
        <>
          {/* Filters */}
          <form onSubmit={handleSearch} className="flex gap-3 mb-6 flex-wrap">
            <div className="flex-1 min-w-48">
              <Input
                placeholder="Search products..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />
            </div>
            <div className="min-w-48">
              <Select
                options={categoryOptions}
                value={selectedCategory}
                onChange={(e) => {
                  setSelectedCategory(e.target.value)
                  loadProducts(selectedTenant.name, 1, search, e.target.value)
                }}
              />
            </div>
            <button
              type="submit"
              className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 text-sm"
            >
              Search
            </button>
          </form>

          {/* Products grid */}
          {error && <ErrorAlert message={error} />}
          {loading ? (
            <Spinner size="lg" />
          ) : products.length === 0 ? (
            <div className="text-center py-16 text-gray-400">
              <p className="text-4xl mb-2">🛍️</p>
              <p>No products found</p>
            </div>
          ) : (
            <>
              <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-4">
                {products.map((p) => (
                  <ProductCard key={p.id} product={p} />
                ))}
              </div>
              <Pagination
                page={meta.page}
                pageSize={meta.page_size}
                total={meta.total}
                onPageChange={(pg) => loadProducts(selectedTenant.name, pg)}
              />
            </>
          )}
        </>
      )}
    </div>
  )
}