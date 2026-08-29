import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ShieldCheck, Upload, Home, LogOut, UserCheck } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export const Navbar: React.FC = () => {
  const { isAuthenticated, user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  return (
    <nav className="navbar">
      <div className="nav-brand">
        <ShieldCheck className="icon" />
        <span>AI Document Screening</span>
      </div>
      {isAuthenticated && (
        <div className="nav-links">
          <Link to="/"><Home className="icon-sm" /> Home</Link>
          <Link to="/upload"><Upload className="icon-sm" /> Upload</Link>
          <div className="user-info">
            <UserCheck className="icon-sm text-success" />
            <span className="username">{user?.username} (Super Admin)</span>
          </div>
          <button onClick={handleLogout} className="btn-logout">
            <LogOut className="icon-sm" /> Logout
          </button>
        </div>
      )}
    </nav>
  );
};
