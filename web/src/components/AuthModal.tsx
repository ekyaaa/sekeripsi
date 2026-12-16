import React, { useEffect, useRef, useState } from "react";

interface AuthModalProps {
  open: boolean;
  initialError?: string | null;
  submitting: boolean;
  onSubmit: (username: string, password: string) => Promise<void>;
  onClose: () => void;
}

export const AuthModal: React.FC<AuthModalProps> = ({
  open,
  initialError,
  submitting,
  onSubmit,
  onClose,
}) => {
  const [username, setUsername] = useState<string>("");
  const [password, setPassword] = useState<string>("");
  const [localError, setLocalError] = useState<string | null>(initialError ?? null);
  const usernameRef = useRef<HTMLInputElement | null>(null);

  useEffect(() => {
    setLocalError(initialError ?? null);
  }, [initialError, open]);

  useEffect(() => {
    if (!open) return;
    setPassword("");
    requestAnimationFrame(() => {
      usernameRef.current?.focus();
    });
  }, [open]);

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape" && !submitting) {
        e.stopPropagation();
        onClose();
      }
    };
    window.addEventListener("keydown", onKey, true);
    return () => window.removeEventListener("keydown", onKey, true);
  }, [open, submitting, onClose]);

  if (!open) return null;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const cleanUser = username.trim();
    if (!cleanUser || !password) {
      setLocalError("Username dan password wajib diisi.");
      return;
    }
    setLocalError(null);
    try {
      await onSubmit(cleanUser, password);
    } catch (err) {
      setLocalError(err instanceof Error ? err.message : "Gagal masuk ke sistem revisi.");
    }
  };

  return (
    <div
      className="revision-modal-backdrop"
      role="presentation"
      onClick={(e) => {
        if (e.target === e.currentTarget && !submitting) onClose();
      }}
    >
      <div
        className="revision-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="auth-modal-title"
      >
        <div className="revision-modal-header">
          <div>
            <h2 id="auth-modal-title" className="revision-modal-title">
              Masuk ke Catatan Revisi
            </h2>
            <p className="revision-modal-loc">
              Naskah skripsi tetap terbuka untuk dibaca. Fitur catatan dan sorotan revisi hanya untuk mahasiswa dan dosen pembimbing.
            </p>
          </div>
          <button
            type="button"
            className="toolbar-btn"
            onClick={onClose}
            disabled={submitting}
            aria-label="Tutup dialog masuk"
          >
            Tutup
          </button>
        </div>

        <form onSubmit={handleSubmit} className="revision-field">
          <div className="revision-field">
            <label htmlFor="auth-username" className="revision-field-label">
              Username
            </label>
            <input
              id="auth-username"
              ref={usernameRef}
              type="text"
              autoComplete="username"
              className="revision-input"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder="Input username"
              disabled={submitting}
              required
            />
          </div>

          <div className="revision-field">
            <label htmlFor="auth-password" className="revision-field-label">
              Password
            </label>
            <input
              id="auth-password"
              type="password"
              autoComplete="current-password"
              className="revision-input"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Masukkan password akun"
              disabled={submitting}
              required
            />
          </div>

          {localError && (
            <div className="revision-error-inline" role="alert">
              {localError}
            </div>
          )}

          <div className="revision-modal-actions">
            <button
              type="button"
              className="toolbar-btn"
              onClick={onClose}
              disabled={submitting}
            >
              Batal
            </button>
            <button
              type="submit"
              className="revision-primary-btn"
              disabled={submitting || !username.trim() || !password}
            >
              {submitting ? "Memeriksa..." : "Masuk"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
