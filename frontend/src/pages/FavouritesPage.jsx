/**
 * User's favourite products page (bonus feature).
 */
import React, { useState, useEffect } from 'react'
import { favouriteApi } from '../services/api'
import ProductCard from '../components/ProductCard'
import { Spinner, ErrorAlert, Pagination } from '../components/ui'

export default function FavouritesPage() {
  const [favourites, setFavourites] = useState([])
  const [meta, setMeta] = useState({ total: 0, page: 1, page_size: 20 })
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const loadFavourites = async (page = 1) => {
    setLoading(true)
    try {
      const res = await favouriteApi.list({ page, page_size: 20 })
      setFavourites(res.data.items)
      setMeta({ total: res.data.total, page, page_size: 20 })
    } catch {
      setError('Failed to load favourites')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { loadFavourites() }, [])

  if (loading) return <Spinner size="lg" />

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <h1 className="text-2xl font-bold text-gray-900 mb-6">❤ My Favourites ({meta.total})</h1>
      {error && <ErrorAlert message={error} />}

      {favourites.length === 0 ? (
        <div className="text-center py-16">
          <p className="text-5xl mb-4">🤍</p>
          <p className="text-gray-500">No favourites yet. Heart a product to save it here.</p>
        </div>
      ) : (
        <>
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-4">
            {favourites.map(({ product }) =>
              product ? (
                <ProductCard
                  key={product.id}
                  product={product}
                  isFavourite={true}
                  onFavouriteToggle={() => loadFavourites(meta.page)}
                />
              ) : null
            )}
          </div>
          <Pagination
            page={meta.page}
            pageSize={meta.page_size}
            total={meta.total}
            onPageChange={loadFavourites}
          />
        </>
      )}
    </div>
  )
}