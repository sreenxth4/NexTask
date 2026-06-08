import { Navigate } from 'react-router-dom';

/**
 * ProtectedRoute — wraps routes that require authentication.
 * Redirects to /login if no access token is found.
 */
export default function ProtectedRoute({ children }) {
  const token = localStorage.getItem('access_token');

  if (!token) {
    return <Navigate to="/login" replace />;
  }

  return children;
}
