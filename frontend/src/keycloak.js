/**
 * Keycloak configuration.
 * CONFIGURE: Update these values to match your Keycloak setup.
 *
 * Setup:
 * 1. Create a public client called 'ecommerce-frontend' in your Keycloak realm
 * 2. Set Valid Redirect URIs: http://localhost:3000/*
 * 3. Set Web Origins: http://localhost:3000
 */
import Keycloak from 'keycloak-js'

const keycloakConfig = {
  url: import.meta.env.VITE_KEYCLOAK_URL || 'http://localhost:8080',
  realm: import.meta.env.VITE_KEYCLOAK_REALM || 'ecommerce',
  clientId: import.meta.env.VITE_KEYCLOAK_CLIENT_ID || 'ecommerce-frontend',
}

const keycloak = new Keycloak(keycloakConfig)

export default keycloak