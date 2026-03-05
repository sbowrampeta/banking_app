import { useState, useEffect } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { accountsAPI } from '../services/api';
import '../styles/dashboard.css';

function DashboardPage({ user }) {
  const [accounts, setAccounts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    fetchAccounts();
  }, []);

  const fetchAccounts = async () => {
    try {
      const response = await accountsAPI.listAccounts();
      setAccounts(response.data);
    } catch (err) {
      setError('Failed to load accounts');
    } finally {
      setLoading(false);
    }
  };

  const handleCreateAccount = async (accountType) => {
    try {
      await accountsAPI.createAccount(accountType);
      fetchAccounts();
    } catch (err) {
      setError('Failed to create account');
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('user');
    navigate('/login');
  };

  return (
    <div className="dashboard-container">
      <header className="dashboard-header">
        <h1>Banking Dashboard</h1>
        <div className="header-actions">
          <span>Welcome, {user?.full_name}</span>
          <button onClick={handleLogout} className="logout-btn">
            Logout
          </button>
        </div>
      </header>

      <main className="dashboard-main">
        <section className="accounts-section">
          <h2>Your Accounts</h2>
          {error && <div className="error-message">{error}</div>}

          {loading ? (
            <p>Loading accounts...</p>
          ) : accounts.length === 0 ? (
            <p>No accounts yet. Create one to get started.</p>
          ) : (
            <div className="accounts-grid">
              {accounts.map((account) => (
                <div key={account.id} className="account-card">
                  <h3>{account.account_type.toUpperCase()}</h3>
                  <p className="account-number">{account.account_number}</p>
                  <p className="balance">
                    Balance: <strong>${account.balance.toFixed(2)}</strong>
                  </p>
                  <p className="interest-rate">
                    Interest Rate: {account.interest_rate}%
                  </p>
                  <Link
                    to={`/account/${account.id}`}
                    className="account-link"
                  >
                    Manage Account
                  </Link>
                </div>
              ))}
            </div>
          )}

          <div className="create-account-section">
            <h3>Create New Account</h3>
            <div className="button-group">
              <button
                onClick={() => handleCreateAccount('savings')}
                className="btn-primary"
              >
                Create Savings Account
              </button>
              <button
                onClick={() => handleCreateAccount('checking')}
                className="btn-primary"
              >
                Create Checking Account
              </button>
            </div>
          </div>
        </section>
      </main>
    </div>
  );
}

export default DashboardPage;
