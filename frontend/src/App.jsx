import { useState, useEffect } from 'react'
import './App.css'
import LiveKitModal from './components/LiveKitModal';

function App() {
  const [showSupport, setShowSupport] = useState(false);
  const [theme, setTheme] = useState('light');

  // Load theme from localStorage on mount
  useEffect(() => {
    const savedTheme = localStorage.getItem('theme') || 'light';
    setTheme(savedTheme);
    document.documentElement.setAttribute('data-theme', savedTheme);
  }, []);

  const toggleTheme = () => {
    const newTheme = theme === 'light' ? 'dark' : 'light';
    setTheme(newTheme);
    document.documentElement.setAttribute('data-theme', newTheme);
    localStorage.setItem('theme', newTheme);
  };

  const handleSupportClick = () => {
    setShowSupport(true)
  }

  return (
    <div className="app">
      <header className="header">
        <div className="logo">
          Tech Mahindra
          <span className="logo-subtitle">Customer Support Center</span>
        </div>
        <div className="nav-container">
          <nav>
            <a href="#services">Services</a>
            <a href="#support">Support</a>
            <a href="#contact">Contact</a>
          </nav>
          <button className="theme-toggle" onClick={toggleTheme} aria-label="Toggle theme">
            {theme === 'light' ? '🌙' : '☀️'}
          </button>
        </div>
      </header>

      <main>
        <section className="hero">
          <h1>Welcome to Tech Mahindra Support</h1>
          <p>24/7 AI-Powered Customer Service at Your Fingertips</p>
        </section>

        <section className="services-grid" id="services">
          <div className="service-card">
            <div className="service-icon">📞</div>
            <h3>Account Management</h3>
            <p>Check balance, update information, and manage your account settings</p>
          </div>
          
          <div className="service-card">
            <div className="service-icon">📦</div>
            <h3>Order Tracking</h3>
            <p>Track your orders in real-time and get delivery updates</p>
          </div>
          
          <div className="service-card">
            <div className="service-icon">🔧</div>
            <h3>Technical Support</h3>
            <p>Get help with technical issues and troubleshooting</p>
          </div>
          
          <div className="service-card">
            <div className="service-icon">🎫</div>
            <h3>Support Tickets</h3>
            <p>Create and track support tickets for complex issues</p>
          </div>
          
          <div className="service-card">
            <div className="service-icon">💳</div>
            <h3>Billing Support</h3>
            <p>Get help with billing inquiries and payment issues</p>
          </div>
          
          <div className="service-card">
            <div className="service-icon">📅</div>
            <h3>Schedule Callback</h3>
            <p>Book a callback from our human support team</p>
          </div>
        </section>

        <section className="support-section" id="support">
          <h2>Need Immediate Assistance?</h2>
          <p>Our AI-powered support agent is available 24/7 to help you with your queries. Click the button below to start a conversation.</p>
        </section>

        <button className="support-button" onClick={handleSupportClick}>
          Talk to Support Agent
        </button>
      </main>

      <footer className="footer">
        <p>&copy; 2025 Tech Mahindra. All rights reserved.</p>
        <p>AI-Powered Customer Support System</p>
      </footer>

      {showSupport && <LiveKitModal setShowSupport={setShowSupport}/>}
    </div>
  )
}

export default App