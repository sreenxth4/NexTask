import { useState, useEffect } from 'react';
import api from '../api/axios';

export default function Dashboard() {
  const [tasks, setTasks] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  // Create task form
  const [showForm, setShowForm] = useState(false);
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [priority, setPriority] = useState('medium');
  const [status, setStatus] = useState('todo');
  const [dueDate, setDueDate] = useState('');
  const [creating, setCreating] = useState(false);

  // Filters
  const [filterStatus, setFilterStatus] = useState('');
  const [filterPriority, setFilterPriority] = useState('');

  // Edit
  const [editingId, setEditingId] = useState(null);
  const [editData, setEditData] = useState({});

  const user = JSON.parse(localStorage.getItem('user') || '{}');

  const fetchTasks = async () => {
    setLoading(true);
    try {
      const params = { page: 1, limit: 50 };
      if (filterStatus) params.status = filterStatus;
      if (filterPriority) params.priority = filterPriority;

      const response = await api.get('/tasks', { params });
      setTasks(response.data.tasks);
      setTotal(response.data.total);
    } catch (err) {
      setError('Failed to load tasks');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTasks();
  }, [filterStatus, filterPriority]);

  const handleCreate = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');
    setCreating(true);

    try {
      const taskData = { title, description, priority, status };
      if (dueDate) taskData.due_date = dueDate;

      await api.post('/tasks', taskData);
      setSuccess('Task created successfully!');
      setTitle('');
      setDescription('');
      setPriority('medium');
      setStatus('todo');
      setDueDate('');
      setShowForm(false);
      fetchTasks();
      setTimeout(() => setSuccess(''), 3000);
    } catch (err) {
      const detail = err.response?.data?.detail;
      setError(typeof detail === 'string' ? detail : 'Failed to create task');
    } finally {
      setCreating(false);
    }
  };

  const handleDelete = async (taskId) => {
    if (!confirm('Delete this task?')) return;
    setError('');
    try {
      await api.delete(`/tasks/${taskId}`);
      setSuccess('Task deleted');
      fetchTasks();
      setTimeout(() => setSuccess(''), 3000);
    } catch (err) {
      setError('Failed to delete task');
    }
  };

  const startEdit = (task) => {
    setEditingId(task.id);
    setEditData({
      title: task.title,
      description: task.description || '',
      status: task.status,
      priority: task.priority,
      due_date: task.due_date || '',
    });
  };

  const handleUpdate = async (taskId) => {
    setError('');
    try {
      const updatePayload = { ...editData };
      if (!updatePayload.due_date) delete updatePayload.due_date;
      await api.patch(`/tasks/${taskId}`, updatePayload);
      setEditingId(null);
      setSuccess('Task updated!');
      fetchTasks();
      setTimeout(() => setSuccess(''), 3000);
    } catch (err) {
      setError('Failed to update task');
    }
  };

  const getStatusBadge = (s) => {
    const map = {
      todo: 'badge-todo',
      in_progress: 'badge-in-progress',
      done: 'badge-done',
    };
    const labels = {
      todo: 'To Do',
      in_progress: 'In Progress',
      done: 'Done',
    };
    return <span className={`badge ${map[s] || ''}`}>{labels[s] || s}</span>;
  };

  const getPriorityBadge = (p) => {
    const map = {
      low: 'badge-low',
      medium: 'badge-medium',
      high: 'badge-high',
    };
    return <span className={`badge ${map[p] || ''}`}>{p}</span>;
  };

  // Stats
  const todoCount = tasks.filter(t => t.status === 'todo').length;
  const inProgressCount = tasks.filter(t => t.status === 'in_progress').length;
  const doneCount = tasks.filter(t => t.status === 'done').length;

  return (
    <div className="page-container">
      <div className="dashboard-header">
        <div>
          <h1>Dashboard</h1>
          <span className="user-badge">
            {user.role === 'admin' ? '👑 Admin' : '👤 User'}
          </span>
        </div>
        <button
          className="btn btn-primary"
          onClick={() => setShowForm(!showForm)}
        >
          {showForm ? '✕ Cancel' : '+ New Task'}
        </button>
      </div>

      {error && <div className="message message-error">⚠ {error}</div>}
      {success && <div className="message message-success">✓ {success}</div>}

      {/* Stats */}
      <div className="stats-row">
        <div className="stat-card">
          <div className="stat-value">{total}</div>
          <div className="stat-label">Total Tasks</div>
        </div>
        <div className="stat-card">
          <div className="stat-value">{todoCount}</div>
          <div className="stat-label">To Do</div>
        </div>
        <div className="stat-card">
          <div className="stat-value">{inProgressCount}</div>
          <div className="stat-label">In Progress</div>
        </div>
        <div className="stat-card">
          <div className="stat-value">{doneCount}</div>
          <div className="stat-label">Completed</div>
        </div>
      </div>

      {/* Create Task Form */}
      {showForm && (
        <div className="create-task-section">
          <h2>📝 Create New Task</h2>
          <form onSubmit={handleCreate}>
            <div className="form-group">
              <label className="form-label" htmlFor="task-title">Title</label>
              <input
                id="task-title"
                className="form-input"
                type="text"
                placeholder="What needs to be done?"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                required
                autoFocus
              />
            </div>
            <div className="form-group">
              <label className="form-label" htmlFor="task-desc">Description</label>
              <textarea
                id="task-desc"
                className="form-input"
                placeholder="Optional details..."
                value={description}
                onChange={(e) => setDescription(e.target.value)}
              />
            </div>
            <div className="form-row">
              <div className="form-group">
                <label className="form-label" htmlFor="task-priority">Priority</label>
                <select
                  id="task-priority"
                  className="form-input"
                  value={priority}
                  onChange={(e) => setPriority(e.target.value)}
                >
                  <option value="low">Low</option>
                  <option value="medium">Medium</option>
                  <option value="high">High</option>
                </select>
              </div>
              <div className="form-group">
                <label className="form-label" htmlFor="task-status">Status</label>
                <select
                  id="task-status"
                  className="form-input"
                  value={status}
                  onChange={(e) => setStatus(e.target.value)}
                >
                  <option value="todo">To Do</option>
                  <option value="in_progress">In Progress</option>
                  <option value="done">Done</option>
                </select>
              </div>
              <div className="form-group">
                <label className="form-label" htmlFor="task-due">Due Date</label>
                <input
                  id="task-due"
                  className="form-input"
                  type="date"
                  value={dueDate}
                  onChange={(e) => setDueDate(e.target.value)}
                />
              </div>
            </div>
            <button
              type="submit"
              className="btn btn-primary"
              disabled={creating}
            >
              {creating ? 'Creating...' : 'Create Task'}
            </button>
          </form>
        </div>
      )}

      {/* Filters */}
      <div className="filters-row">
        <select
          className="filter-select"
          value={filterStatus}
          onChange={(e) => setFilterStatus(e.target.value)}
          aria-label="Filter by status"
        >
          <option value="">All Statuses</option>
          <option value="todo">To Do</option>
          <option value="in_progress">In Progress</option>
          <option value="done">Done</option>
        </select>
        <select
          className="filter-select"
          value={filterPriority}
          onChange={(e) => setFilterPriority(e.target.value)}
          aria-label="Filter by priority"
        >
          <option value="">All Priorities</option>
          <option value="low">Low</option>
          <option value="medium">Medium</option>
          <option value="high">High</option>
        </select>
      </div>

      {/* Task List */}
      {loading ? (
        <div className="loading-spinner">
          <div className="spinner"></div>
        </div>
      ) : tasks.length === 0 ? (
        <div className="empty-state">
          <div className="icon">📋</div>
          <h3>No tasks yet</h3>
          <p>Create your first task to get started!</p>
        </div>
      ) : (
        <div className="tasks-grid">
          {tasks.map((task, index) => (
            <div
              key={task.id}
              className="task-card"
              style={{ animationDelay: `${index * 0.05}s` }}
            >
              {editingId === task.id ? (
                /* Edit Mode */
                <div>
                  <div className="form-group">
                    <input
                      className="form-input"
                      value={editData.title}
                      onChange={(e) => setEditData({ ...editData, title: e.target.value })}
                      placeholder="Title"
                    />
                  </div>
                  <div className="form-group">
                    <textarea
                      className="form-input"
                      value={editData.description}
                      onChange={(e) => setEditData({ ...editData, description: e.target.value })}
                      placeholder="Description"
                    />
                  </div>
                  <div className="form-row">
                    <select
                      className="form-input"
                      value={editData.status}
                      onChange={(e) => setEditData({ ...editData, status: e.target.value })}
                    >
                      <option value="todo">To Do</option>
                      <option value="in_progress">In Progress</option>
                      <option value="done">Done</option>
                    </select>
                    <select
                      className="form-input"
                      value={editData.priority}
                      onChange={(e) => setEditData({ ...editData, priority: e.target.value })}
                    >
                      <option value="low">Low</option>
                      <option value="medium">Medium</option>
                      <option value="high">High</option>
                    </select>
                  </div>
                  <div className="task-card-actions" style={{ marginTop: '0.75rem' }}>
                    <button className="btn btn-primary btn-sm" onClick={() => handleUpdate(task.id)}>
                      Save
                    </button>
                    <button className="btn btn-secondary btn-sm" onClick={() => setEditingId(null)}>
                      Cancel
                    </button>
                  </div>
                </div>
              ) : (
                /* View Mode */
                <>
                  <div className="task-card-header">
                    <h3>{task.title}</h3>
                    <div className="task-card-actions">
                      <button className="btn btn-secondary btn-sm" onClick={() => startEdit(task)}>
                        ✏️ Edit
                      </button>
                      <button className="btn btn-danger btn-sm" onClick={() => handleDelete(task.id)}>
                        🗑️
                      </button>
                    </div>
                  </div>
                  {task.description && (
                    <p className="description">{task.description}</p>
                  )}
                  <div className="task-card-meta">
                    {getStatusBadge(task.status)}
                    {getPriorityBadge(task.priority)}
                    {task.due_date && (
                      <span className="badge badge-due">📅 {task.due_date}</span>
                    )}
                  </div>
                </>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
