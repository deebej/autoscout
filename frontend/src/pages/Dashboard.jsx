import { Link } from 'react-router-dom';
import { useState } from 'react';
import axios from 'axios';

const API_URL = 'http://localhost:8001';

const Dashboard = ({ products, loading, refreshProducts }) => {
  const [refreshingId, setRefreshingId] = useState(null);

  // Function to refresh a specific product
  const handleRefresh = async (productId) => {
    try {
      setRefreshingId(productId);
      await axios.post(`${API_URL}/products/${productId}/refresh`);
      await refreshProducts();
    } catch (error) {
      console.error('Error refreshing product:', error);
    } finally {
      setRefreshingId(null);
    }
  };

  // Function to delete a specific product
  const handleDelete = async (productId) => {
    try {
      await axios.delete(`${API_URL}/products/${productId}`);
      await refreshProducts();
    } catch (error) {
      console.error('Error deleting product:', error);
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-500"></div>
      </div>
    );
  }

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold">Product Dashboard</h1>
        <Link 
          to="/add-product"
          className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-md"
        >
          Add New Product
        </Link>
      </div>

      {products.length === 0 ? (
        <div className="bg-gray-50 p-8 text-center rounded-lg border border-gray-200">
          <h2 className="text-xl font-semibold mb-2">No products yet</h2>
          <p className="text-gray-600 mb-4">Start tracking product prices by adding your first product.</p>
          <Link 
            to="/add-product"
            className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-md inline-block"
          >
            Add Your First Product
          </Link>
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="min-w-full bg-white rounded-lg overflow-hidden shadow-md">
            <thead className="bg-gray-100 text-gray-700">
              <tr>
                <th className="py-3 px-4 text-left">Product</th>
                <th className="py-3 px-4 text-left">Current Price</th>
                <th className="py-3 px-4 text-left">Threshold</th>
                <th className="py-3 px-4 text-left">Status</th>
                <th className="py-3 px-4 text-left">Last Updated</th>
                <th className="py-3 px-4 text-left">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {products.map((product) => {
                // Get the latest price history entry (if available)
                const latestPrice = product.price_history && product.price_history.length > 0 
                  ? product.price_history[0] 
                  : null;
                
                return (
                  <tr key={product.id} className="hover:bg-gray-50">
                    <td className="py-3 px-4">
                      <Link to={`/products/${product.id}`} className="text-blue-600 hover:text-blue-800 font-medium">
                        {product.name}
                      </Link>
                      <div className="text-xs text-gray-500 truncate max-w-xs">{product.url}</div>
                    </td>
                    <td className="py-3 px-4 font-medium">
                      {latestPrice ? `$${latestPrice.price.toFixed(2)}` : 'N/A'}
                    </td>
                    <td className="py-3 px-4">
                      {product.threshold_price ? `$${product.threshold_price.toFixed(2)}` : 'Not set'}
                    </td>
                    <td className="py-3 px-4">
                      {latestPrice && latestPrice.is_good_deal ? (
                        <span className="bg-green-100 text-green-800 px-2 py-1 rounded-full text-xs font-medium">
                          Good Deal!
                        </span>
                      ) : (
                        <span className="bg-gray-100 text-gray-800 px-2 py-1 rounded-full text-xs font-medium">
                          Regular Price
                        </span>
                      )}
                    </td>
                    <td className="py-3 px-4 text-sm text-gray-500">
                      {latestPrice ? new Date(latestPrice.scraped_at).toLocaleString() : 'Never'}
                    </td>
                    <td className="py-3 px-4">
                      <button
                        onClick={() => handleRefresh(product.id)}
                        disabled={refreshingId === product.id}
                        className="text-blue-600 hover:text-blue-800 mr-2 disabled:opacity-50"
                      >
                        {refreshingId === product.id ? (
                          <span>Refreshing...</span>
                        ) : (
                          <span>Refresh</span>
                        )}
                      </button>
                      <button
                        onClick={() => handleDelete(product.id)}
                        className="text-red-600 hover:text-red-800"
                      >
                        Delete
                      </button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};

export default Dashboard;