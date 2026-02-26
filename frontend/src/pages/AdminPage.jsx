/**
 * Platform admin panel - manage tenants and users.
 * Requires 'admin' role.
 */
import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { tenantApi, userApi } from '../services/api'
import { useAuth } from '../context/AuthContext'
import { Button, Card, Badge, Spinner, ErrorAlert, SuccessAlert, Modal, Input, Pagination } from '../components/ui'

const ROLE_COLORS = { admin: 'blue', tenant: 'yellow', user: 'gray' }

export default function AdminPage() {
  const { isAdmin } = useAuth()
  const navigate = useNavigate()
  const [tab, setTab] = useState('tenants')

  useEffect(() => {
    if (!isAdmin()) navigate('/')
  }, [])

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <h1 className="text-2xl font-bold text-gray-900 mb-6">Admin Panel</h1>

      {/* Tabs */}
      <div className="flex gap-2 mb-6">
        {['tenants', 'users'].map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={`px-4 py-2 rounded-lg text-sm font-medium capitalize transition-colors
              ${tab === t ? 'bg-blue-600 text-white' : 'bg-gray-100 text-gray-700 hover:bg-gray-200'}`}
          >
            {t}
          </button>
        ))}
      </div>

      {tab === 'tenants' ? <TenantsTab /> : <UsersTab />}
    </div>
  )
}

// ─── Tenants Tab ──────────────────────────────────────────────────────────────

function TenantsTab() {
  const [tenants, setTenants] = useState([])
  const [meta, setMeta] = useState({ total: 0, page: 1, page_size: 20 })
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [success, setSuccess] = useState(null)
  const [showModal, setShowModal] = useState(false)
  const [form, setForm] = useState({ name: '', display_name: '', description: '' })
  const [saving, setSaving] = useState(false)

  const load = async (page = 1) => {
    setLoading(true)
    try {
      const res = await tenantApi.list({ page, page_size: 20 })
      setTenants(res.data.items)
      setMeta({ total: res.data.total, page, page_size: 20 })
    } catch { setError('Failed to load tenants') }
    finally { setLoading(false) }
  }

  useEffect(() => { load() }, [])

  const handleCreate = async (e) => {
    e.preventDefault()
    setSaving(true)
    try {
      await tenantApi.create(form)
      setSuccess('Tenant created')
      setShowModal(false)
      setForm({ name: '', display_name: '', description: '' })
      load()
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to create tenant')
    } finally { setSaving(false) }
  }

  const handleToggleActive = async (tenant) => {
    try {
      await tenantApi.update(tenant.name, { is_active: !tenant.is_active })
      setSuccess('Tenant updated')
      load(meta.page)
    } catch { setError('Failed to update tenant') }
  }

  const handleDelete = async (tenantName) => {
    if (!window.confirm(`Delete tenant "${tenantName}"? This will delete all associated data.`)) return
    try {
      await tenantApi.delete(tenantName)
      setSuccess('Tenant deleted')
      load(meta.page)
    } catch { setError('Failed to delete tenant') }
  }

  return (
    <>
      <div className="flex justify-between items-center mb-4">
        <p className="text-gray-600 text-sm">{meta.total} tenants</p>
        <Button onClick={() => setShowModal(true)}>+ Add Tenant</Button>
      </div>

      {error && <ErrorAlert message={error} />}
      {success && <SuccessAlert message={success} />}

      {loading ? <Spinner /> : (
        <Card className="overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-gray-50 border-b">
              <tr>
                {['Name', 'Display Name', 'Status', 'Actions'].map(h => (
                  <th key={h} className="text-left px-4 py-3 text-gray-600 font-medium">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {tenants.map((t) => (
                <tr key={t.id} className="hover:bg-gray-50">
                  <td className="px-4 py-3 font-mono text-xs text-gray-600">{t.name}</td>
                  <td className="px-4 py-3 font-medium text-gray-900">{t.display_name}</td>
                  <td className="px-4 py-3">
                    <Badge color={t.is_active ? 'green' : 'red'}>
                      {t.is_active ? 'Active' : 'Inactive'}
                    </Badge>
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex gap-2">
                      <Button size="sm" variant="outline" onClick={() => handleToggleActive(t)}>
                        {t.is_active ? 'Deactivate' : 'Activate'}
                      </Button>
                      <Button size="sm" variant="danger" onClick={() => handleDelete(t.name)}>Delete</Button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
      )}

      <Pagination page={meta.page} pageSize={meta.page_size} total={meta.total} onPageChange={load} />

      <Modal isOpen={showModal} onClose={() => setShowModal(false)} title="New Tenant">
        <form onSubmit={handleCreate} className="space-y-4">
          <Input
            label="Slug (URL name)"
            placeholder="my-brand"
            value={form.name}
            onChange={(e) => setForm({ ...form, name: e.target.value.toLowerCase().replace(/[^a-z0-9-]/g, '') })}
            required
          />
          <Input
            label="Display Name"
            value={form.display_name}
            onChange={(e) => setForm({ ...form, display_name: e.target.value })}
            required
          />
          <div className="space-y-1">
            <label className="block text-sm font-medium text-gray-700">Description</label>
            <textarea
              className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              rows={2}
              value={form.description}
              onChange={(e) => setForm({ ...form, description: e.target.value })}
            />
          </div>
          <div className="flex gap-3">
            <Button type="button" variant="secondary" className="flex-1" onClick={() => setShowModal(false)}>Cancel</Button>
            <Button type="submit" className="flex-1" disabled={saving}>{saving ? 'Creating...' : 'Create'}</Button>
          </div>
        </form>
      </Modal>
    </>
  )
}

// ─── Users Tab ────────────────────────────────────────────────────────────────

function UsersTab() {
  const [users, setUsers] = useState([])
  const [meta, setMeta] = useState({ total: 0, page: 1, page_size: 20 })
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [success, setSuccess] = useState(null)

  const load = async (page = 1) => {
    setLoading(true)
    try {
      const res = await userApi.list({ page, page_size: 20 })
      setUsers(res.data.items)
      setMeta({ total: res.data.total, page, page_size: 20 })
    } catch { setError('Failed to load users') }
    finally { setLoading(false) }
  }

  useEffect(() => { load() }, [])

  const handleRoleChange = async (user, role) => {
    try {
      await userApi.update(user.id, { role })
      setSuccess('Role updated')
      load(meta.page)
    } catch { setError('Failed to update role') }
  }

  const handleToggleActive = async (user) => {
    try {
      await userApi.update(user.id, { is_active: !user.is_active })
      setSuccess('User status updated')
      load(meta.page)
    } catch { setError('Failed to update user') }
  }

  return (
    <>
      {error && <ErrorAlert message={error} />}
      {success && <SuccessAlert message={success} />}
      {loading ? <Spinner /> : (
        <Card className="overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-gray-50 border-b">
              <tr>
                {['Username', 'Email', 'Role', 'Status', 'Actions'].map(h => (
                  <th key={h} className="text-left px-4 py-3 text-gray-600 font-medium">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {users.map((u) => (
                <tr key={u.id} className="hover:bg-gray-50">
                  <td className="px-4 py-3 font-medium text-gray-900">{u.username}</td>
                  <td className="px-4 py-3 text-gray-600">{u.email}</td>
                  <td className="px-4 py-3">
                    <select
                      value={u.role}
                      onChange={(e) => handleRoleChange(u, e.target.value)}
                      className="text-xs border border-gray-200 rounded px-2 py-1"
                    >
                      <option value="user">User</option>
                      <option value="tenant">Tenant</option>
                      <option value="admin">Admin</option>
                    </select>
                  </td>
                  <td className="px-4 py-3">
                    <Badge color={u.is_active ? 'green' : 'gray'}>
                      {u.is_active ? 'Active' : 'Inactive'}
                    </Badge>
                  </td>
                  <td className="px-4 py-3">
                    <Button size="sm" variant="outline" onClick={() => handleToggleActive(u)}>
                      {u.is_active ? 'Deactivate' : 'Activate'}
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
      )}
      <Pagination page={meta.page} pageSize={meta.page_size} total={meta.total} onPageChange={load} />
    </>
  )
}