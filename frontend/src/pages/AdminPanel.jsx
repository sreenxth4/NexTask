import { useState, useEffect } from 'react';
import api from '../api/axios';

export default function AdminPanel() {
  const [users, setUsers] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const currentUser = JSON.parse(localStorage.getItem('user') || '{}');

  const fetchUsers = async () => {
    setLoading(true);
    setError('');
    try {
      const response = await api.get('/admin/users', {
        params: { skip: 0, limit: 100 },
      });
      setUsers(response.data.users);
      setTotal(response.data.total);
    } catch (err) {
      if (err.response?.status === 403) {
        setError('Access denied. Admin privileges required.');
      } else {
        setError('Failed to load users');
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchUsers();
  }, []);

  const handleRoleChange = async (userId, newRole) => {
    setError('');
    setSuccess('');
    try {
      await api.patch(`/admin/users/${userId}/role`, { role: newRole });
      setSuccess(`Role updated to "${newRole}" successfully`);
      fetchUsers();
      setTimeout(() => setSuccess(''), 3000);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to update role');
    }
  };

  const handleStatusToggle = async (userId, currentStatus) => {
    setError('');
    setSuccess('');
    try {
      await api.patch(`/admin/users/${userId}/status`, { is_active: !currentStatus });
      setSuccess(`User ${!currentStatus ? 'activated' : 'deactivated'} successfully`);
      fetchUsers();
      setTimeout(() => setSuccess(''), 3000);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to update status');
    }
  };

  const handleDeleteUser = async (userId, email) => {
    if (!confirm(`Are you sure you want to permanently delete user "${email}"? This will also delete all their tasks.`)) return;
    setError('');
    setSuccess('');
    try {
      await api.delete(`/admin/users/${userId}`);
      setSuccess(`User "${email}" deleted successfully`);
      fetchUsers();
      setTimeout(() => setSuccess(''), 3000);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to delete user');
    }
  };

  // Stats
  const adminCount = users.filter(u => u.role === 'admin').length;
  const activeCount = users.filter(u => u.is_active).length;
  const inactiveCount = users.filter(u => !u.is_active).length;

  return (
    <div className="page-container">
      <div className="dashboard-header">
        <div>
          <h1>Admin Panel</h1>
          <span className="user-badge">👑 Admin Dashboard</span>
        </div>
      </div>

      {error && <div className="message message-error">⚠ {error}</div>}
      {success && <div className="message message-success">✓ {success}</div>}

      {/* Admin Stats */}
      <div className="stats-row">
        <div className="stat-card">
          <div className="stat-value">{total}</div>
          <div className="stat-label">Total Users</div>
        </div>
        <div className="stat-card">
          <div className="stat-value">{adminCount}</div>
          <div className="stat-label">Admins</div>
        </div>
        <div className="stat-card">
          <div className="stat-value">{activeCount}</div>
          <div className="stat-label">Active</div>
        </div>
        <div className="stat-card">
          <div className="stat-value">{inactiveCount}</div>
          <div className="stat-label">Inactive</div>
        </div>
      </div>

      {/* Role-Based Access Info */}
      <div className="create-task-section" style={{ marginBottom: '1.5rem' }}>
        <h2>🔐 Role-Based Access Control</h2>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem', marginTop: '1rem' }}>
          <div>
            <h3 style={{ fontSize: '0.95rem', fontWeight: 700, color: 'var(--accent-primary)', marginBottom: '0.5rem' }}>
              👤 User Role
            </h3>
            <ul style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', paddingLeft: '1.2rem', lineHeight: 1.8 }}>
              <li>Create, read, update, delete <strong>own</strong> tasks only</li>
              <li>View own profile</li>
              <li>Cannot access admin panel</li>
              <li>Cannot see other users' tasks</li>
            </ul>
          </div>
          <div>
            <h3 style={{ fontSize: '0.95rem', fontWeight: 700, color: 'var(--color-warning)', marginBottom: '0.5rem' }}>
              👑 Admin Role
            </h3>
            <ul style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', paddingLeft: '1.2rem', lineHeight: 1.8 }}>
              <li>View and manage <strong>all</strong> users' tasks</li>
              <li>Promote/demote users</li>
              <li>Activate/deactivate accounts</li>
              <li>Delete users and their data</li>
            </ul>
          </div>
        </div>
      </div>

      {/* Users Table */}
      {loading ? (
        <div className="loading-spinner">
          <div className="spinner"></div>
        </div>
      ) : (
        <div className="admin-table-container">
          <table className="admin-table">
            <thead>
              <tr>
                <th>Email</th>
                <th>Role</th>
                <th>Status</th>
                <th>Created</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {users.map((user) => {
                const isSelf = user.id === currentUser.id;
                return (
                  <tr key={user.id}>
                    <td style={{ fontWeight: 600 }}>
                      {user.email}
                      {isSelf && (
                        <span style={{
                          marginLeft: '0.5rem',
                          fontSize: '0.7rem',
                          color: 'var(--accent-primary)',
                          background: 'rgba(108, 99, 255, 0.1)',
                          padding: '0.15rem 0.4rem',
                          borderRadius: '4px',
                          fontWeight: 700,
                        }}>
                          YOU
                        </span>
                      )}
                    </td>
                    <td>
                      <select
                        className="filter-select"
                        value={user.role}
                        onChange={(e) => handleRoleChange(user.id, e.target.value)}
                        disabled={isSelf}
                        style={{
                          background: user.role === 'admin'
                            ? 'rgba(108, 99, 255, 0.15)'
                            : 'rgba(139, 139, 158, 0.1)',
                          color: user.role === 'admin'
                            ? 'var(--accent-primary)'
                            : 'var(--text-secondary)',
                          fontWeight: 700,
                          fontSize: '0.75rem',
                          textTransform: 'uppercase',
                          cursor: isSelf ? 'not-allowed' : 'pointer',
                        }}
                      >
                        <option value="user">User</option>
                        <option value="admin">Admin</option>
                      </select>
                    </td>
                    <td>
                      <span
                        className={`badge ${user.is_active ? 'badge-done' : 'badge-todo'}`}
                        style={{ cursor: isSelf ? 'default' : 'pointer' }}
                        onClick={() => !isSelf && handleStatusToggle(user.id, user.is_active)}
                        title={isSelf ? '' : `Click to ${user.is_active ? 'deactivate' : 'activate'}`}
                      >
                        {user.is_active ? '● Active' : '○ Inactive'}
                      </span>
                    </td>
                    <td style={{ color: 'var(--text-secondary)', fontSize: '0.85rem' }}>
                      {new Date(user.created_at).toLocaleDateString()}
                    </td>
                    <td>
                      {!isSelf ? (
                        <button
                          className="btn btn-danger btn-sm"
                          onClick={() => handleDeleteUser(user.id, user.email)}
                          title="Delete user"
                        >
                          🗑️ Delete
                        </button>
                      ) : (
                        <span style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>—</span>
                      )}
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
}
