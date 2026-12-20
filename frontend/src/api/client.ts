import type { ApiErrorEnvelope, AuthTokens, UserRole } from './types';

const API_ROOT = '/api';
const ACCESS_TOKEN_KEY = 'healthcare.access';
const REFRESH_TOKEN_KEY = 'healthcare.refresh';
const ROLE_KEY = 'healthcare.role';

export class ApiError extends Error {
  constructor(
    message: string,
    readonly status: number,
    readonly code: string,
    readonly details: unknown = null,
  ) {
    super(message);
    this.name = 'ApiError';
  }
}

type RequestOptions = Omit<RequestInit, 'body'> & {
  auth?: boolean;
  body?: unknown;
  retryOnUnauthorized?: boolean;
};

let refreshInProgress: Promise<string> | null = null;

function apiUrl(path: string): string {
  return `${API_ROOT}${path.startsWith('/') ? path : `/${path}`}`;
}

function readError(status: number, payload: unknown): ApiError {
  if (
    typeof payload === 'object' &&
    payload !== null &&
    'error' in payload
  ) {
    const envelope = payload as ApiErrorEnvelope;
    return new ApiError(
      envelope.error.message || 'The request failed.',
      status,
      envelope.error.code || 'request_error',
      envelope.error.details,
    );
  }

  const details =
    typeof payload === 'string' || payload === null ? payload : payload;
  return new ApiError(
    status === 401
      ? 'Your session has expired or you are not signed in.'
      : 'The request could not be completed.',
    status,
    status === 401 ? 'authentication_required' : 'request_error',
    details,
  );
}

async function readPayload(response: Response): Promise<unknown> {
  if (response.status === 204) {
    return undefined;
  }

  const text = await response.text();
  if (!text) {
    return undefined;
  }

  try {
    return JSON.parse(text) as unknown;
  } catch {
    return text;
  }
}

function saveAccessToken(access: string): void {
  window.sessionStorage.setItem(ACCESS_TOKEN_KEY, access);
}

export function saveTokens(tokens: AuthTokens, role: UserRole): void {
  window.sessionStorage.setItem(ACCESS_TOKEN_KEY, tokens.access);
  window.sessionStorage.setItem(REFRESH_TOKEN_KEY, tokens.refresh);
  window.sessionStorage.setItem(ROLE_KEY, role);
}

export function getStoredRole(): UserRole | null {
  const role = window.sessionStorage.getItem(ROLE_KEY);
  return role === 'admin' || role === 'user' ? role : null;
}

export function hasSession(): boolean {
  return Boolean(window.sessionStorage.getItem(ACCESS_TOKEN_KEY));
}

export function logout(): void {
  window.sessionStorage.removeItem(ACCESS_TOKEN_KEY);
  window.sessionStorage.removeItem(REFRESH_TOKEN_KEY);
  window.sessionStorage.removeItem(ROLE_KEY);
  window.dispatchEvent(new Event('healthcare:logout'));
}

async function refreshAccessToken(): Promise<string> {
  if (refreshInProgress) {
    return refreshInProgress;
  }

  const refresh = window.sessionStorage.getItem(REFRESH_TOKEN_KEY);
  if (!refresh) {
    logout();
    throw new ApiError('Please sign in again.', 401, 'authentication_required');
  }

  refreshInProgress = (async () => {
    const response = await fetch(apiUrl('/auth/token/refresh/'), {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ refresh }),
    });
    const payload = await readPayload(response);

    if (!response.ok) {
      throw readError(response.status, payload);
    }

    if (
      typeof payload !== 'object' ||
      payload === null ||
      !('access' in payload) ||
      typeof payload.access !== 'string'
    ) {
      throw new ApiError(
        'The token refresh response was invalid.',
        500,
        'invalid_refresh_response',
      );
    }

    saveAccessToken(payload.access);
    return payload.access;
  })()
    .catch((error: unknown) => {
      logout();
      throw error;
    })
    .finally(() => {
      refreshInProgress = null;
    });

  return refreshInProgress;
}

export async function apiRequest<T>(
  path: string,
  options: RequestOptions = {},
): Promise<T> {
  const {
    auth = true,
    body,
    retryOnUnauthorized = true,
    headers: initialHeaders,
    ...requestInit
  } = options;
  const headers = new Headers(initialHeaders);

  if (body !== undefined && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }

  const access = auth
    ? window.sessionStorage.getItem(ACCESS_TOKEN_KEY)
    : null;
  if (access) {
    headers.set('Authorization', `Bearer ${access}`);
  }

  const response = await fetch(apiUrl(path), {
    ...requestInit,
    headers,
    body: body === undefined ? undefined : JSON.stringify(body),
  });

  if (response.status === 401 && auth && retryOnUnauthorized) {
    if (!window.sessionStorage.getItem(REFRESH_TOKEN_KEY)) {
      logout();
    } else {
      await refreshAccessToken();
      return apiRequest<T>(path, {
        ...options,
        retryOnUnauthorized: false,
      });
    }
  }

  const payload = await readPayload(response);
  if (!response.ok) {
    throw readError(response.status, payload);
  }

  return payload as T;
}

export function formatErrorDetails(details: unknown): string | null {
  if (details === null || details === undefined) {
    return null;
  }
  if (typeof details === 'string') {
    return details;
  }
  return JSON.stringify(details, null, 2);
}
