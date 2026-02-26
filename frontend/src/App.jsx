/**
 * Main app component with routing.
 */
import React from 'react'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider, useAuth } from './context/AuthContext'
import { CartProvider } from './context/CartContext'
import Navbar from './components/Navbar'
import StorePage from './pages/StorePage'
import CartPage from './pages/CartPage'
import OrdersPage from './pages/OrdersPage'
import FavouritesPage from './pages/FavouritesPage'
import TenantManagePage from './pages/TenantManagePage'
import AdminPage from './pages/AdminPage'
import { Spinner } from './components/ui'
import './index.css'

function AppRoutes() {
  const { initialized, authenticated } = useAuth()

  if (!initialized) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <Spinner size="lg" />
        <p className="ml-3 text-gray-600">Connecting to Keycloak...</p>
      </div>
    )
  }

  if (!authenticated) {
    // Keycloak will handle redirect to login
    return <div className="min-h-screen flex items-center justify-center text-gray-500">Redirecting to login...</div>
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <main>
        <Routes>
          <Route path="/" element={<StorePage />} />
          <Route path="/cart" element={<CartPage />} />
          <Route path="/orders" element={<OrdersPage />} />
          <Route path="/favourites" element={<FavouritesPage />} />
          <Route path="/manage/:tenantName" element={<TenantManagePage />} />
          <Route path="/admin" element={<AdminPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
    </div>
  )
}

export default function App() {
  return (
    <BrowserRouter future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
      <AuthProvider>
        <CartProvider>
          <AppRoutes />
        </CartProvider>
      </AuthProvider>
    </BrowserRouter>
  )
}