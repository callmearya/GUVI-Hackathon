import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext.jsx';

const links = [
  { to: '/', label: 'Dashboard' },
  { to: '/chat', label: 'Therapy Chat' },
  { to: '/mood', label: 'Mood Journal' },
  { to: '/wellness', label: 'Wellness Plan' }
];

export default function AppShell({ children }) {
  const { user, logout } = useAuth();
  const location = useLocation();

  return (
    <div className="min-h-screen bg-slate-100">
      <header className="bg-white shadow">
        <nav className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
          <div className="flex items-center gap-3">
            <span className="text-xl font-semibold text-primary">ArogyaSathi</span>
            <span className="rounded-full bg-primary/10 px-3 py-1 text-xs font-medium text-primary">
              Free & Open Source
            </span>
          </div>
          <div className="flex items-center gap-6">
            {links.map((link) => (
              <Link
                key={link.to}
                to={link.to}
                className={`text-sm font-medium ${location.pathname === link.to ? 'text-primary' : 'text-slate-500 hover:text-primary'}`}
              >
                {link.label}
              </Link>
            ))}
          </div>
          <div className="flex items-center gap-3 text-sm text-slate-600">
            <span>{user?.full_name}</span>
            <button
              type="button"
              onClick={logout}
              className="rounded-md border border-primary px-3 py-1 text-primary transition hover:bg-primary hover:text-white"
            >
              Sign out
            </button>
          </div>
        </nav>
      </header>
      <main className="mx-auto mt-8 w-full max-w-6xl px-6 pb-16">{children}</main>
    </div>
  );
}
