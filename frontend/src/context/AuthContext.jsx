/**
 * Auth context providing Keycloak state throughout the app.
 * Wraps Keycloak initialization and exposes user info + roles.
 */
import React, { createContext, useContext, useEffect, useRef, useState } from 'react'
import keycloak from '../keycloak'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [authState, setAuthState] = useState({
    initialized: false,
    authenticated: false,
    user: null,
    token: null,
  })
  const initRef = useRef(false)

  useEffect(() => {
    // Guard against double initialization (React StrictMode calls effects twice in dev)
    if (initRef.current) return
    initRef.current = true

    keycloak
      .init({
        onLoad: 'login-required',  // Redirect to Keycloak if not logged in
        checkLoginIframe: false,
      })
      .then((authenticated) => {
        if (authenticated) {
          const parsed = keycloak.tokenParsed
          setAuthState({
            initialized: true,
            authenticated: true,
            user: {
              id: parsed?.sub,
              username: parsed?.preferred_username,
              email: parsed?.email,
              roles: parsed?.realm_access?.roles || [],
              tenant: parsed?.tenant || null,
            },
            token: keycloak.token,
          })
        } else {
          setAuthState({ initialized: true, authenticated: false, user: null, token: null })
        }
      })
      .catch(() => {
        setAuthState({ initialized: true, authenticated: false, user: null, token: null })
      })

    // Listen for token refresh events
    keycloak.onTokenExpired = () => keycloak.updateToken(30)
  }, [])

  const logout = () => keycloak.logout({ redirectUri: window.location.origin })

  const isAdmin = () => authState.user?.roles?.includes('admin') ?? false
  const isTenant = () => authState.user?.roles?.includes('tenant') ?? false
  const isUser = () => authState.authenticated

  return (
    <AuthContext.Provider value={{ ...authState, logout, isAdmin, isTenant, isUser }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used within AuthProvider')
  return ctx
}