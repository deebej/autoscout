import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import axios from 'axios';
import { Line } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';

// Register ChartJS components
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
);

const API_URL = 'http://localhost:8001';

const ProductDetail = () => {
  const { id } = useParams();
  const [product, setProduct] = useState(null);
  const [priceHistory, setPriceHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchProductDetails = async () => {
      try {
        setLoading(true);
        // Fetch product details
        const productResponse = await axios.get(`${API_URL}/products/${id}`);
        setProduct(productResponse.data);

        // Fetch price history
        const historyResponse = await axios.get(`${API_URL}/products/${id}/history`);
        setPriceHistory(historyResponse.data);

        setError(null);
      } catch (err) {
        console.error('Error fetching product details:', err);
        setError('Failed to fetch product details. Please try again later.');
      } finally {
        setLoading(false);
      }
    };

    fetchProductDetails();
  }, [id]);

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-500"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-4">
        {error}
      </div>
    );
  }

  if (!product) {
    return (
      <div className="text-center py-8">
        <h2 className="text-xl font-semibold mb-4">Product not found</h2>
        <Link to="/" className="text-blue-600 hover:text-blue-800">
          Return to Dashboard
        </Link>
      </div>
    );
  }

  // Sort price history by date (oldest to newest)
  const sortedHistory = [...priceHistory].sort(
    (a, b) => new Date(a.scraped_at) - new Date(b.scraped_at)
  );

  // Prepare chart data
  const chartData = {
    labels: sortedHistory.map(item => {
      const date = new Date(item.scraped_at);
      return date.toLocaleDateString();
    }),
    datasets: [
      {
        label: 'Price History',
        data: sortedHistory.map(item => item.price),
        borderColor: 'rgb(59, 130, 246)',
        backgroundColor: 'rgba(59, 130, 246, 0.5)',
        tension: 0.1,
      },
      // Add threshold line if available
      ...(product.threshold_price ? [
        {
          label: 'Threshold Price',
          data: Array(sortedHistory.length).fill(product.threshold_price),
          borderColor: 'rgb(239, 68, 68)',
          borderDash: [5, 5],
          borderWidth: 2,
          pointRadius: 0,
          fill: false,
        }
      ] : [])
    ],
  };

  const chartOptions = {
    responsive: true,
    plugins: {
      legend: {
        position: 'top',
      },
      title: {
        display: true,
        text: 'Price History',
      },
      tooltip: {
        callbacks: {
          label: function(context) {
            return `$${context.raw.toFixed(2)}`;
          }
        }
      }
    },
    scales: {
      y: {
        ticks: {
          callback: function(value) {
            return '$' + value.toFixed(2);
          }
        }
      }
    }
  };

  return (
    <div>
      <div className="mb-6">
        <Link to="/" className="text-blue-600 hover:text-blue-800">
          &larr; Back to Dashboard
        </Link>
      </div>

      <div className="bg-white rounded-lg shadow-md p-6 mb-6">
        <h1 className="text-2xl font-bold mb-2">{product.name}</h1>
        <a 
          href={product.url} 
          target="_blank" 
          rel="noopener noreferrer"
          className="text-blue-600 hover:text-blue-800 text-sm mb-4 inline-block"
        >
          {product.url}
        </a>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-4">
          <div className="bg-gray-50 p-4 rounded-lg">
            <div className="text-sm text-gray-500">Current Price</div>
            <div className="text-xl font-bold">
              {sortedHistory.length > 0 ? 
                `$${sortedHistory[sortedHistory.length - 1].price.toFixed(2)}` : 
                'N/A'}
            </div>
          </div>

          <div className="bg-gray-50 p-4 rounded-lg">
            <div className="text-sm text-gray-500">Threshold Price</div>
            <div className="text-xl font-bold">
              {product.threshold_price ? 
                `$${product.threshold_price.toFixed(2)}` : 
                'Not set'}
            </div>
          </div>

          <div className="bg-gray-50 p-4 rounded-lg">
            <div className="text-sm text-gray-500">Status</div>
            <div>
              {sortedHistory.length > 0 && sortedHistory[sortedHistory.length - 1].is_good_deal ? (
                <span className="bg-green-100 text-green-800 px-2 py-1 rounded-full text-sm font-medium">
                  Good Deal!
                </span>
              ) : (
                <span className="bg-gray-100 text-gray-800 px-2 py-1 rounded-full text-sm font-medium">
                  Regular Price
                </span>
              )}
            </div>
          </div>
        </div>
      </div>

      <div className="bg-white rounded-lg shadow-md p-6">
        <h2 className="text-xl font-semibold mb-4">Price History</h2>
        
        {sortedHistory.length === 0 ? (
          <div className="text-center py-8 text-gray-500">
            No price history available yet.
          </div>
        ) : (
          <div className="h-80">
            <Line data={chartData} options={chartOptions} />
          </div>
        )}
      </div>
    </div>
  );
};

export default ProductDetail;