/**
 * User's order history page with pagination.
 */
import React, { useState, useEffect } from 'react'
import { orderApi } from '../services/api'
import { Spinner, ErrorAlert, Card, Badge, Pagination } from '../components/ui'

const STATUS_COLORS = { confirmed: 'green', pending: 'yellow', cancelled: 'red' }

export default function OrdersPage() {
  const [orders, setOrders] = useState([])
  const [meta, setMeta] = useState({ total: 0, page: 1, page_size: 10 })
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [expanded, setExpanded] = useState(null)

  const loadOrders = async (page = 1) => {
    setLoading(true)
    try {
      const res = await orderApi.list({ page, page_size: 10 })
      setOrders(res.data.items)
      setMeta({ total: res.data.total, page: res.data.page, page_size: res.data.page_size })
    } catch {
      setError('Failed to load orders')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { loadOrders() }, [])

  if (loading) return <Spinner size="lg" />
  if (error) return <div className="p-4"><ErrorAlert message={error} /></div>

  return (
    <div className="max-w-4xl mx-auto px-4 py-8">
      <h1 className="text-2xl font-bold text-gray-900 mb-6">Order History</h1>

      {orders.length === 0 ? (
        <div className="text-center py-16">
          <p className="text-5xl mb-4">📋</p>
          <p className="text-gray-500">No orders yet. Start shopping!</p>
        </div>
      ) : (
        <>
          <div className="space-y-4">
            {orders.map((order) => (
              <Card key={order.id} className="overflow-hidden">
                <div
                  className="p-4 flex items-center justify-between cursor-pointer hover:bg-gray-50"
                  onClick={() => setExpanded(expanded === order.id ? null : order.id)}
                >
                  <div>
                    <p className="text-xs text-gray-400 font-mono">#{order.id.slice(0, 8)}...</p>
                    <p className="font-medium text-gray-900">{order.total_quantity} items</p>
                    <p className="text-xs text-gray-500">
                      {new Date(order.created_at).toLocaleDateString('en-US', {
                        year: 'numeric', month: 'short', day: 'numeric'
                      })}
                    </p>
                  </div>
                  <div className="text-right flex flex-col items-end gap-2">
                    <Badge color={STATUS_COLORS[order.status] || 'gray'}>
                      {order.status}
                    </Badge>
                    <p className="font-bold text-blue-600 text-lg">${order.total_amount.toFixed(2)}</p>
                  </div>
                </div>

                {/* Expanded items */}
                {expanded === order.id && (
                  <div className="border-t bg-gray-50 p-4">
                    <h4 className="text-sm font-medium text-gray-700 mb-3">Order Items</h4>
                    <div className="space-y-2">
                      {order.items.map((item) => (
                        <div key={item.id} className="flex justify-between items-center text-sm">
                          <div>
                            <p className="font-medium text-gray-800">{item.product?.name || 'Product'}</p>
                            <p className="text-gray-400 text-xs">
                              {item.quantity} × ${item.unit_price.toFixed(2)}
                            </p>
                          </div>
                          <p className="font-semibold text-gray-900">${item.subtotal.toFixed(2)}</p>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </Card>
            ))}
          </div>
          <Pagination
            page={meta.page}
            pageSize={meta.page_size}
            total={meta.total}
            onPageChange={loadOrders}
          />
        </>
      )}
    </div>
  )
}