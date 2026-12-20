import { useState, type FormEvent } from 'react';

import { apiRequest, saveTokens } from '../../api/client';
import type { LoginResponse, RegisteredUser, UserRole } from '../../api/types';
import { ErrorNotice, SuccessNotice } from '../../components/Feedback';

interface AuthPanelProps {
  onAuthenticated: (role: UserRole) => void;
}

type AuthMode = 'login' | 'register';

const demoAdminEmail =
  import.meta.env.VITE_DEMO_ADMIN_EMAIL || 'demo.admin@example.test';
const demoAdminPassword =
  import.meta.env.VITE_DEMO_ADMIN_PASSWORD || 'DemoAdmin123!';

export default function AuthPanel({ onAuthenticated }: AuthPanelProps) {
  const [mode, setMode] = useState<AuthMode>('login');
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState<unknown>(null);
  const [success, setSuccess] = useState('');
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setSuccess('');
    setSubmitting(true);

    try {
      if (mode === 'register') {
        await apiRequest<RegisteredUser>('/auth/register/', {
          method: 'POST',
          auth: false,
          retryOnUnauthorized: false,
          body: { name, email, password },
        });
        setSuccess('Account created. Sign in with your new credentials.');
        setMode('login');
        setName('');
        setPassword('');
      } else {
        const login = await apiRequest<LoginResponse>('/auth/login/', {
          method: 'POST',
          auth: false,
          retryOnUnauthorized: false,
          body: { email, password },
        });
        saveTokens(login, login.user.role);
        onAuthenticated(login.user.role);
      }
    } catch (requestError) {
      setError(requestError);
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <main className="auth-layout">
      <section className="auth-card">
        <div className="brand-mark" aria-hidden="true">
          H
        </div>
        <p className="eyebrow">Healthcare API console</p>
        <h1>Test your care workspace</h1>
        <p className="muted">
          Sign in to manage patient, doctor, and assignment records.
        </p>

        <div className="segmented-control" role="tablist" aria-label="Account">
          <button
            type="button"
            className={mode === 'login' ? 'selected' : ''}
            role="tab"
            aria-selected={mode === 'login'}
            onClick={() => {
              setMode('login');
              setError(null);
              setSuccess('');
            }}
          >
            Sign in
          </button>
          <button
            type="button"
            className={mode === 'register' ? 'selected' : ''}
            role="tab"
            aria-selected={mode === 'register'}
            onClick={() => {
              setMode('register');
              setError(null);
              setSuccess('');
            }}
          >
            Create account
          </button>
        </div>

        <form className="form-stack" onSubmit={handleSubmit}>
          {mode === 'register' && (
            <label>
              Full name
              <input
                autoComplete="name"
                required
                value={name}
                onChange={(event) => setName(event.target.value)}
              />
            </label>
          )}
          <label>
            Email
            <input
              type="email"
              autoComplete="email"
              required
              value={email}
              onChange={(event) => setEmail(event.target.value)}
            />
          </label>
          <label>
            Password
            <input
              type="password"
              autoComplete={mode === 'login' ? 'current-password' : 'new-password'}
              minLength={mode === 'register' ? 8 : undefined}
              required
              value={password}
              onChange={(event) => setPassword(event.target.value)}
            />
          </label>
          {mode === 'login' && (
            <button
              className="button button-quiet"
              type="button"
              onClick={() => {
                setEmail(demoAdminEmail);
                setPassword(demoAdminPassword);
                setError(null);
                setSuccess('');
              }}
            >
              Fill Demo Admin
            </button>
          )}
          <ErrorNotice error={error} />
          {success && <SuccessNotice>{success}</SuccessNotice>}
          <button className="button button-primary button-wide" disabled={submitting}>
            {submitting
              ? 'Please wait…'
              : mode === 'login'
                ? 'Sign in'
                : 'Create account'}
          </button>
        </form>
        <p className="fine-print">
          API errors and validation details are displayed here for manual testing.
        </p>
      </section>
    </main>
  );
}
