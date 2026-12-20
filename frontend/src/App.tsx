import { useEffect, useState } from 'react';

import { getStoredRole, hasSession, logout } from './api/client';
import type { UserRole } from './api/types';
import AuthPanel from './features/auth/AuthPanel';
import DoctorsTab from './features/doctors/DoctorsTab';
import MappingsTab from './features/mappings/MappingsTab';
import PatientsTab from './features/patients/PatientsTab';

type Tab = 'patients' | 'doctors' | 'mappings';

const tabs: { id: Tab; label: string; number: string }[] = [
  { id: 'patients', label: 'Patients', number: '01' },
  { id: 'doctors', label: 'Doctors', number: '02' },
  { id: 'mappings', label: 'Care teams', number: '03' },
];

export default function App() {
  const [authenticated, setAuthenticated] = useState(hasSession);
  const [role, setRole] = useState<UserRole | null>(getStoredRole);
  const [activeTab, setActiveTab] = useState<Tab>('patients');

  useEffect(() => {
    const handleLogout = () => {
      setAuthenticated(false);
      setRole(null);
    };
    window.addEventListener('healthcare:logout', handleLogout);
    return () => window.removeEventListener('healthcare:logout', handleLogout);
  }, []);

  if (!authenticated) {
    return (
      <AuthPanel
        onAuthenticated={(authenticatedRole) => {
          setAuthenticated(true);
          setRole(authenticatedRole);
          setActiveTab('patients');
        }}
      />
    );
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <a className="brand" href="/" aria-label="Healthcare API console home">
          <span className="brand-mark">H</span>
          <span>
            <strong>Careboard</strong>
            <small>API test console</small>
          </span>
        </a>
        <div className="sidebar-label">Workspace</div>
        <nav className="main-nav" aria-label="Main navigation">
          {tabs.map((tab) => (
            <button
              className={`nav-item${activeTab === tab.id ? ' active' : ''}`}
              key={tab.id}
              type="button"
              onClick={() => setActiveTab(tab.id)}
            >
              <span className="nav-number">{tab.number}</span>
              {tab.label}
              {activeTab === tab.id && <span className="nav-indicator" />}
            </button>
          ))}
        </nav>
        <div className="sidebar-footer">
          <div className="connection-indicator">
            <span className="status-dot" />
            <span>API session active</span>
          </div>
          <button className="logout-button" type="button" onClick={logout}>
            <span aria-hidden="true">↗</span> Sign out
          </button>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <p className="eyebrow">Healthcare system</p>
            <h1>
              {activeTab === 'patients'
                ? 'Patient records'
                : activeTab === 'doctors'
                  ? 'Doctor directory'
                  : 'Patient care teams'}
            </h1>
          </div>
          <div className="topbar-actions">
            <span className={`role-badge${role === 'admin' ? ' role-admin' : ''}`}>
              {role ?? 'Role unavailable'}
            </span>
            <div className="api-status">
              <span className="status-dot" />
              <span>Connected through local API proxy</span>
            </div>
          </div>
        </header>
        <div className="content-wrap">
          {activeTab === 'patients' && <PatientsTab />}
          {activeTab === 'doctors' && <DoctorsTab />}
          {activeTab === 'mappings' && <MappingsTab />}
        </div>
      </main>
    </div>
  );
}
