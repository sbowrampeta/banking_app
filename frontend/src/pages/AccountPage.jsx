import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { accountsAPI, transactionsAPI } from '../services/api';
import '../styles/account.css';

function AccountPage() {
  const { accountId } = useParams();
  const navigate = useNavigate();
  const [account, setAccount] = useState(null);
  const [transactions, setTransactions] = useState([]);
  const [ledger, setLedger] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [activeTab, setActiveTab] = useState('overview');
  const [showTransactionForm, setShowTransactionForm] = useState(false);
  const [transactionType, setTransactionType] = useState('deposit');
  const [amount, setAmount] = useState('');
  const [description, setDescription] = useState('');
  const [toAccountId, setToAccountId] = useState('');

  useEffect(() => {
    fetchAccountData();
  }, [accountId]);

  const fetchAccountData = async () => {
    try {
      const [accountRes, historyRes, ledgerRes] = await Promise.all([
        accountsAPI.getAccount(accountId),
        transactionsAPI.getHistory(accountId),
        transactionsAPI.getLedger(accountId),
      ]);
      setAccount(accountRes.data);
      setTransactions(historyRes.data);
      setLedger(ledgerRes.data);
    } catch (err) {
      setError('Failed to load account data');
    } finally {
      setLoading(false);
    }
  };

  const handleTransaction = async (e) => {
    e.preventDefault();
    setError('');

    try {
      if (transactionType === 'deposit') {
        await transactionsAPI.deposit(accountId, parseFloat(amount), description);
      } else if (transactionType === 'withdraw') {
        await transactionsAPI.withdraw(accountId, parseFloat(amount), description);
      } else if (transactionType === 'transfer') {
        await transactionsAPI.transfer(
          accountId,
          parseInt(toAccountId),
          parseFloat(amount),
          description
        );
      }
      setAmount('');
      setDescription('');
      setToAccountId('');
      setShowTransactionForm(false);
      fetchAccountData();
    } catch (err) {
      setError(err.response?.data?.detail || 'Transaction failed');
    }
  };

  if (loading) return <div className="account-container">Loading...</div>;

  return (
    <div className="account-container">
      <header className="account-header">
        <button onClick={() => navigate('/dashboard')} className="back-btn">
          ← Back to Dashboard
        </button>
        <h1>{account?.account_type.toUpperCase()} Account</h1>
      </header>

      {error && <div className="error-message">{error}</div>}

      <div className="account-overview">
        <div className="overview-card">
          <p className="label">Account Number</p>
          <p className="value">{account?.account_number}</p>
        </div>
        <div className="overview-card">
          <p className="label">Current Balance</p>
          <p className="value balance">${account?.balance.toFixed(2)}</p>
        </div>
        <div className="overview-card">
          <p className="label">Interest Rate</p>
          <p className="value">{account?.interest_rate}% p.a.</p>
        </div>
      </div>

      <div className="tabs">
        <button
          className={`tab ${activeTab === 'overview' ? 'active' : ''}`}
          onClick={() => setActiveTab('overview')}
        >
          Overview
        </button>
        <button
          className={`tab ${activeTab === 'transactions' ? 'active' : ''}`}
          onClick={() => setActiveTab('transactions')}
        >
          Transactions
        </button>
        <button
          className={`tab ${activeTab === 'ledger' ? 'active' : ''}`}
          onClick={() => setActiveTab('ledger')}
        >
          Audit Trail
        </button>
      </div>

      <div className="tab-content">
        {activeTab === 'overview' && (
          <div className="overview-tab">
            <button
              onClick={() => setShowTransactionForm(!showTransactionForm)}
              className="btn-primary"
            >
              {showTransactionForm ? 'Cancel' : 'New Transaction'}
            </button>

            {showTransactionForm && (
              <form onSubmit={handleTransaction} className="transaction-form">
                <div className="form-group">
                  <label>Transaction Type</label>
                  <select
                    value={transactionType}
                    onChange={(e) => setTransactionType(e.target.value)}
                  >
                    <option value="deposit">Deposit</option>
                    <option value="withdraw">Withdrawal</option>
                    <option value="transfer">Transfer</option>
                  </select>
                </div>

                {transactionType === 'transfer' && (
                  <div className="form-group">
                    <label>To Account ID</label>
                    <input
                      type="number"
                      value={toAccountId}
                      onChange={(e) => setToAccountId(e.target.value)}
                      required
                    />
                  </div>
                )}

                <div className="form-group">
                  <label>Amount</label>
                  <input
                    type="number"
                    step="0.01"
                    value={amount}
                    onChange={(e) => setAmount(e.target.value)}
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Description</label>
                  <input
                    type="text"
                    value={description}
                    onChange={(e) => setDescription(e.target.value)}
                  />
                </div>

                <button type="submit" className="btn-primary">
                  Confirm Transaction
                </button>
              </form>
            )}
          </div>
        )}

        {activeTab === 'transactions' && (
          <div className="transactions-tab">
            {transactions.length === 0 ? (
              <p>No transactions yet</p>
            ) : (
              <table className="transactions-table">
                <thead>
                  <tr>
                    <th>Date</th>
                    <th>Type</th>
                    <th>Amount</th>
                    <th>Status</th>
                    <th>Description</th>
                  </tr>
                </thead>
                <tbody>
                  {transactions.map((txn) => (
                    <tr key={txn.id}>
                      <td>{new Date(txn.created_at).toLocaleDateString()}</td>
                      <td>{txn.transaction_type}</td>
                      <td>${txn.amount.toFixed(2)}</td>
                      <td>{txn.status}</td>
                      <td>{txn.description}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        )}

        {activeTab === 'ledger' && (
          <div className="ledger-tab">
            {ledger.length === 0 ? (
              <p>No ledger entries</p>
            ) : (
              <table className="ledger-table">
                <thead>
                  <tr>
                    <th>Date</th>
                    <th>Debit</th>
                    <th>Credit</th>
                    <th>Hash (Tamper Detection)</th>
                  </tr>
                </thead>
                <tbody>
                  {ledger.map((entry) => (
                    <tr key={entry.id}>
                      <td>{new Date(entry.created_at).toLocaleDateString()}</td>
                      <td>${entry.debit.toFixed(2)}</td>
                      <td>${entry.credit.toFixed(2)}</td>
                      <td className="hash">{entry.entry_hash.substring(0, 16)}...</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default AccountPage;
