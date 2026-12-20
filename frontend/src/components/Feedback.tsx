import { ApiError, formatErrorDetails } from '../api/client';

interface ErrorNoticeProps {
  error: unknown;
  conflict?: boolean;
}

export function ErrorNotice({ error, conflict = false }: ErrorNoticeProps) {
  if (!error) {
    return null;
  }

  const isApiError = error instanceof ApiError;
  const title = isApiError
    ? `${error.status} · ${error.code}`
    : 'Request failed';
  const message = isApiError ? error.message : 'An unexpected error occurred.';
  const details = isApiError ? formatErrorDetails(error.details) : null;

  return (
    <div
      className={`notice notice-error${conflict ? ' notice-conflict' : ''}`}
      role="alert"
    >
      <strong>{conflict ? 'Already assigned' : title}</strong>
      <span>{message}</span>
      {details && <pre>{details}</pre>}
    </div>
  );
}

interface SuccessNoticeProps {
  children: string;
}

export function SuccessNotice({ children }: SuccessNoticeProps) {
  return (
    <div className="notice notice-success" role="status">
      {children}
    </div>
  );
}
