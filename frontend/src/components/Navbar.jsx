import { Link } from 'react-router-dom';

const Navbar = () => {
  return (
    <nav className="bg-blue-600 text-white shadow-md">
      <div className="container mx-auto px-4 py-3 flex justify-between items-center">
        <Link to="/" className="text-xl font-bold">AutoScout</Link>
        <div className="flex space-x-4">
          <Link to="/" className="hover:text-blue-200">Dashboard</Link>
          <Link to="/add-product" className="bg-blue-700 hover:bg-blue-800 px-4 py-2 rounded-md">
            Add Product
          </Link>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;