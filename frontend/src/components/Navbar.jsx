/**
 * Top navigation bar - shows links based on user role.
 */
import React from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { useCart } from '../context/CartContext'
import { Badge, Button } from './ui'

export default function Navbar() {
  const { user, logout, isAdmin, isTenant } = useAuth()
  const { totalItems } = useCart()
  const navigate = useNavigate()

  return (
    <nav className="bg-white border-b border-gray-200 sticky top-0 z-40">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <Link to="/" className="flex items-center gap-2">
            <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center">
              <span className="text-white font-bold text-sm">EC</span>
            </div>
            <span className="font-semibold text-gray-900">E-Commerce</span>
          </Link>

          {/* Nav Links */}
          <div className="hidden md:flex items-center gap-6">
            <Link to="/" className="text-gray-600 hover:text-gray-900 text-sm">Store</Link>
            <Link to="/orders" className="text-gray-600 hover:text-gray-900 text-sm">My Orders</Link>
            <Link to="/favourites" className="text-gray-600 hover:text-gray-900 text-sm">❤ Favourites</Link>
            {isTenant() && (
              <Link to={`/manage/${user.tenant}`} className="text-gray-600 hover:text-gray-900 text-sm">
                Manage Store
              </Link>
            )}
            {isAdmin() && (
              <Link to="/admin" className="text-gray-600 hover:text-gray-900 text-sm font-medium text-blue-600">
                Admin Panel
              </Link>
            )}
          </div>

          {/* Right side */}
          <div className="flex items-center gap-3">
            {/* Cart */}
            <button
              onClick={() => navigate('/cart')}
              className="relative p-2 text-gray-600 hover:text-gray-900"
            >
              🛒
              {totalItems > 0 && (
                <span className="absolute -top-1 -right-1 bg-blue-600 text-white text-xs rounded-full w-5 h-5 flex items-center justify-center">
                  {totalItems}
                </span>
              )}
            </button>

            {/* User menu */}
            <div className="flex items-center gap-2">
              <div className="hidden sm:block text-right">
                <p className="text-sm font-medium text-gray-900">{user?.username}</p>
                <p className="text-xs text-gray-500">
                  {isAdmin() ? '👑 Admin' : isTenant() ? '🏪 Tenant' : '👤 User'}
                </p>
              </div>
              <Button variant="secondary" size="sm" onClick={logout}>
                Logout
              </Button>
            </div>
          </div>
        </div>
      </div>
    </nav>
  )
}