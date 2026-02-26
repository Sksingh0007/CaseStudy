/**
 * Product card shown in the product listing grid.
 */
import React, { useState } from 'react'
import { useCart } from '../context/CartContext'
import { favouriteApi } from '../services/api'
import { Badge, Button } from './ui'

export default function ProductCard({ product, isFavourite = false, onFavouriteToggle }) {
  const { addItem } = useCart()
  const [favourite, setFavourite] = useState(isFavourite)
  const [togglingFav, setTogglingFav] = useState(false)

  const handleToggleFavourite = async (e) => {
    e.stopPropagation()
    setTogglingFav(true)
    try {
      await favouriteApi.toggle(product.id)
      setFavourite(!favourite)
      onFavouriteToggle?.()
    } catch (err) {
      console.error('Failed to toggle favourite:', err)
    } finally {
      setTogglingFav(false)
    }
  }

  const inStock = product.available_quantity > 0

  return (
    <div className="bg-white rounded-xl border border-gray-100 shadow-sm hover:shadow-md transition-shadow overflow-hidden">
      {/* Product image placeholder */}
      <div className="h-48 bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center relative">
        <span className="text-5xl">📦</span>
        {/* Favourite button */}
        <button
          onClick={handleToggleFavourite}
          disabled={togglingFav}
          className="absolute top-3 right-3 w-8 h-8 bg-white rounded-full shadow flex items-center justify-center hover:scale-110 transition-transform"
          title={favourite ? 'Remove from favourites' : 'Add to favourites'}
        >
          {favourite ? '❤️' : '🤍'}
        </button>
        {!inStock && (
          <div className="absolute bottom-2 left-2">
            <Badge color="red">Out of Stock</Badge>
          </div>
        )}
      </div>

      <div className="p-4">
        <h3 className="font-semibold text-gray-900 text-sm mb-1 line-clamp-2">{product.name}</h3>
        {product.description && (
          <p className="text-xs text-gray-500 mb-2 line-clamp-2">{product.description}</p>
        )}
        <div className="flex items-center justify-between mt-3">
          <div>
            <p className="text-lg font-bold text-blue-600">${product.price.toFixed(2)}</p>
            <p className="text-xs text-gray-400">{product.available_quantity} in stock</p>
          </div>
          <Button
            size="sm"
            onClick={() => addItem(product)}
            disabled={!inStock}
          >
            Add to Cart
          </Button>
        </div>
      </div>
    </div>
  )
}