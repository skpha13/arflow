import { ApiError } from "../api/client";

interface StatusBannerProps {
  isLoading: boolean;
  error: unknown;
}

export function StatusBanner({ isLoading, error }: StatusBannerProps) {
  if (isLoading) {
    return <div className="status status--loading">Loading…</div>;
  }
  if (error) {
    const message =
      error instanceof ApiError
        ? `${error.body.error}: ${error.body.message}`
        : error instanceof Error
          ? error.message
          : "Unknown error";
    return <div className="status status--error">{message}</div>;
  }
  return null;
}
