import React, { useCallback, useEffect, useMemo, useState } from "react";
import {
  AuthRequiredError,
  changeOwnPassword,
  createMagicLink,
  createManagedUser,
  fetchMagicLinks,
  fetchManagedUsers,
  revokeMagicLink,
  updateManagedUser,
} from "../api/revisionApi";
import type {
  AuthUser,
  MagicLinkRecord,
  ManagedUserRecord,
  UserRole,
} from "../types";

interface AccessManagerModalProps {
  open: boolean;
  user: AuthUser;
  onLogout: () => Promise<void>;
  onAuthExpired: (msg: string) => void;
  onClose: () => void;
}

type ManagerTab = "account" | "magic" | "users";

function formatShortDate(iso: string | null | undefined): string {
  if (!iso) return "-";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso.slice(0, 10);
  return d.toLocaleDateString("id-ID", { day: "2-digit", month: "short", year: "numeric" });
}

function getRoleLabel(role: UserRole, isAdmin: boolean): string {
  if (isAdmin) return "Mahasiswa (Admin)";
  return role === "supervisor" ? "Dosen Pembimbing" : "Mahasiswa";
}

export const AccessManagerModal: React.FC<AccessManagerModalProps> = ({
  open,
  user,
  onLogout,
  onAuthExpired,
  onClose,
}) => {
  const [tab, setTab] = useState<ManagerTab>("account");
  const [busy, setBusy] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);

  // Change password state
  const [currentPw, setCurrentPw] = useState<string>("");
  const [newPw, setNewPw] = useState<string>("");
  const [confirmPw, setConfirmPw] = useState<string>("");

  // Admin: managed users & magic links
  const [users, setUsers] = useState<ManagedUserRecord[]>([]);
  const [magicLinks, setMagicLinks] = useState<MagicLinkRecord[]>([]);
  const [adminLoaded, setAdminLoaded] = useState<boolean>(false);

  // Create magic link form
  const [targetUserId, setTargetUserId] = useState<string>("");
  const [linkLabel, setLinkLabel] = useState<string>("");
  const [expiresDays, setExpiresDays] = useState<number>(7);
  const [maxUses, setMaxUses] = useState<string>("10");
  const [generatedUrl, setGeneratedUrl] = useState<string | null>(null);
  const [copied, setCopied] = useState<boolean>(false);

  // Create new user form
  const [newUsername, setNewUsername] = useState<string>("");
  const [newDisplayName, setNewDisplayName] = useState<string>("");
  const [newRole, setNewRole] = useState<UserRole>("supervisor");
  const [newUserPassword, setNewUserPassword] = useState<string>("");

  // Reset password inline
  const [resetUserId, setResetUserId] = useState<string | null>(null);
  const [resetPwValue, setResetPwValue] = useState<string>("");

  const loadAdminData = useCallback(async () => {
    if (!user.isAdmin) return;
    try {
      const [uList, mList] = await Promise.all([fetchManagedUsers(), fetchMagicLinks()]);
      setUsers(uList);
      setMagicLinks(mList);
      setAdminLoaded(true);
      setTargetUserId((prev) => {
        if (prev && uList.some((u) => u.id === prev && u.active)) return prev;
        const firstSupervisor = uList.find((u) => u.role === "supervisor" && u.active);
        return firstSupervisor?.id ?? uList.find((u) => u.active)?.id ?? "";
      });
    } catch (err) {
      if (err instanceof AuthRequiredError) {
        onAuthExpired(err.message);
      } else {
        setErrorMsg(err instanceof Error ? err.message : "Gagal memuat data akses.");
      }
    }
  }, [user.isAdmin, onAuthExpired]);

  useEffect(() => {
    if (!open) return;
    setErrorMsg(null);
    setSuccessMsg(null);
    setGeneratedUrl(null);
    setCopied(false);
    setTab("account");
    setAdminLoaded(false);
  }, [open]);

  useEffect(() => {
    if (open && user.isAdmin && (tab === "magic" || tab === "users") && !adminLoaded) {
      void loadAdminData();
    }
  }, [open, user.isAdmin, tab, adminLoaded, loadAdminData]);

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape" && !busy) {
        e.stopPropagation();
        onClose();
      }
    };
    window.addEventListener("keydown", onKey, true);
    return () => window.removeEventListener("keydown", onKey, true);
  }, [open, busy, onClose]);

  const activeUserChoices = useMemo(
    () => users.filter((u) => u.active),
    [users]
  );

  if (!open) return null;

  const handleChangePassword = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMsg(null);
    setSuccessMsg(null);
    if (newPw.length < 8) {
      setErrorMsg("Password baru minimal 8 karakter.");
      return;
    }
    if (newPw !== confirmPw) {
      setErrorMsg("Konfirmasi password baru tidak cocok.");
      return;
    }
    setBusy(true);
    try {
      await changeOwnPassword(currentPw, newPw);
      setCurrentPw("");
      setNewPw("");
      setConfirmPw("");
      setSuccessMsg("Password berhasil diperbarui.");
    } catch (err) {
      if (err instanceof AuthRequiredError) {
        onAuthExpired(err.message);
      } else {
        setErrorMsg(err instanceof Error ? err.message : "Gagal mengubah password.");
      }
    } finally {
      setBusy(false);
    }
  };

  const handleCreateMagicLink = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!targetUserId) return;
    setErrorMsg(null);
    setSuccessMsg(null);
    setGeneratedUrl(null);
    setCopied(false);
    setBusy(true);
    try {
      const parsedUses = maxUses === "0" ? null : Number(maxUses);
      const created = await createMagicLink({
        userId: targetUserId,
        label: linkLabel.trim(),
        expiresInDays: expiresDays,
        maxUses: parsedUses,
      });
      if (created.rawToken) {
        const base = `${window.location.origin}${window.location.pathname}`;
        setGeneratedUrl(`${base}#login_token=${encodeURIComponent(created.rawToken)}`);
      }
      setLinkLabel("");
      await loadAdminData();
    } catch (err) {
      if (err instanceof AuthRequiredError) {
        onAuthExpired(err.message);
      } else {
        setErrorMsg(err instanceof Error ? err.message : "Gagal membuat tautan login.");
      }
    } finally {
      setBusy(false);
    }
  };

  const handleCopyGenerated = async () => {
    if (!generatedUrl) return;
    try {
      await navigator.clipboard.writeText(generatedUrl);
      setCopied(true);
      setTimeout(() => setCopied(false), 2500);
    } catch {
      setErrorMsg("Gagal menyalin otomatis. Silakan salin tautan di kotak secara manual.");
    }
  };

  const handleRevokeLink = async (linkId: string) => {
    setErrorMsg(null);
    setSuccessMsg(null);
    setBusy(true);
    try {
      const res = await revokeMagicLink(linkId);
      const count = res.revokedSessionsCount ?? 0;
      setSuccessMsg(
        count > 0
          ? `Tautan dicabut (${count} sesi aktif ikut diputus).`
          : "Tautan login cepat berhasil dicabut."
      );
      await loadAdminData();
    } catch (err) {
      if (err instanceof AuthRequiredError) {
        onAuthExpired(err.message);
      } else {
        setErrorMsg(err instanceof Error ? err.message : "Gagal mencabut tautan.");
      }
    } finally {
      setBusy(false);
    }
  };

  const handleCreateUser = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMsg(null);
    setSuccessMsg(null);
    setBusy(true);
    try {
      await createManagedUser({
        username: newUsername.trim(),
        displayName: newDisplayName.trim(),
        role: newRole,
        password: newUserPassword,
        isAdmin: false,
      });
      setNewUsername("");
      setNewDisplayName("");
      setNewUserPassword("");
      setSuccessMsg("Akun baru berhasil ditambahkan.");
      await loadAdminData();
    } catch (err) {
      if (err instanceof AuthRequiredError) {
        onAuthExpired(err.message);
      } else {
        setErrorMsg(err instanceof Error ? err.message : "Gagal membuat akun baru.");
      }
    } finally {
      setBusy(false);
    }
  };

  const handleToggleUserActive = async (target: ManagedUserRecord) => {
    setErrorMsg(null);
    setSuccessMsg(null);
    setBusy(true);
    try {
      await updateManagedUser(target.id, { active: !target.active });
      await loadAdminData();
    } catch (err) {
      if (err instanceof AuthRequiredError) {
        onAuthExpired(err.message);
      } else {
        setErrorMsg(err instanceof Error ? err.message : "Gagal memperbarui status akun.");
      }
    } finally {
      setBusy(false);
    }
  };

  const handleSaveResetPassword = async (uid: string) => {
    if (resetPwValue.length < 8) {
      setErrorMsg("Password reset minimal 8 karakter.");
      return;
    }
    setErrorMsg(null);
    setSuccessMsg(null);
    setBusy(true);
    try {
      await updateManagedUser(uid, { password: resetPwValue });
      setResetUserId(null);
      setResetPwValue("");
      setSuccessMsg("Password akun berhasil direset.");
    } catch (err) {
      if (err instanceof AuthRequiredError) {
        onAuthExpired(err.message);
      } else {
        setErrorMsg(err instanceof Error ? err.message : "Gagal mereset password.");
      }
    } finally {
      setBusy(false);
    }
  };

  return (
    <div
      className="revision-modal-backdrop"
      role="presentation"
      onClick={(e) => {
        if (e.target === e.currentTarget && !busy) onClose();
      }}
    >
      <div
        className="revision-modal access-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="access-modal-title"
      >
        <div className="revision-modal-header">
          <div>
            <h2 id="access-modal-title" className="revision-modal-title">
              Akun &amp; Kontrol Akses Revisi
            </h2>
            <p className="revision-modal-loc">
              Masuk sebagai <strong>{user.displayName}</strong> (@{user.username}) | {getRoleLabel(user.role, user.isAdmin)}
            </p>
          </div>
          <button
            type="button"
            className="toolbar-btn"
            onClick={onClose}
            disabled={busy}
            aria-label="Tutup dialog akun"
          >
            Tutup
          </button>
        </div>

        <div className="modal-tabs" role="tablist" aria-label="Pengaturan akses">
          <button
            type="button"
            role="tab"
            aria-selected={tab === "account"}
            className={`modal-tab-btn${tab === "account" ? " is-active" : ""}`}
            onClick={() => {
              setTab("account");
              setErrorMsg(null);
              setSuccessMsg(null);
            }}
          >
            Akun Saya
          </button>
          {user.isAdmin && (
            <>
              <button
                type="button"
                role="tab"
                aria-selected={tab === "magic"}
                className={`modal-tab-btn${tab === "magic" ? " is-active" : ""}`}
                onClick={() => {
                  setTab("magic");
                  setErrorMsg(null);
                  setSuccessMsg(null);
                }}
              >
                Tautan Dosen
              </button>
              <button
                type="button"
                role="tab"
                aria-selected={tab === "users"}
                className={`modal-tab-btn${tab === "users" ? " is-active" : ""}`}
                onClick={() => {
                  setTab("users");
                  setErrorMsg(null);
                  setSuccessMsg(null);
                }}
              >
                Kelola Akun
              </button>
            </>
          )}
        </div>

        {errorMsg && (
          <div className="revision-error-inline" role="alert">
            {errorMsg}
          </div>
        )}
        {successMsg && (
          <div className="revision-success-inline" role="status">
            {successMsg}
          </div>
        )}

        {tab === "account" && (
          <div className="revision-field" role="tabpanel">
            <form onSubmit={handleChangePassword} className="revision-field">
              <div className="revision-field">
                <label htmlFor="pw-current" className="revision-field-label">
                  Password Saat Ini
                </label>
                <input
                  id="pw-current"
                  type="password"
                  autoComplete="current-password"
                  className="revision-input"
                  value={currentPw}
                  onChange={(e) => setCurrentPw(e.target.value)}
                  disabled={busy}
                  required
                />
              </div>

              <div className="revision-field">
                <label htmlFor="pw-new" className="revision-field-label">
                  Password Baru (minimal 8 karakter)
                </label>
                <input
                  id="pw-new"
                  type="password"
                  autoComplete="new-password"
                  className="revision-input"
                  value={newPw}
                  onChange={(e) => setNewPw(e.target.value)}
                  disabled={busy}
                  minLength={8}
                  required
                />
              </div>

              <div className="revision-field">
                <label htmlFor="pw-confirm" className="revision-field-label">
                  Ulangi Password Baru
                </label>
                <input
                  id="pw-confirm"
                  type="password"
                  autoComplete="new-password"
                  className="revision-input"
                  value={confirmPw}
                  onChange={(e) => setConfirmPw(e.target.value)}
                  disabled={busy}
                  minLength={8}
                  required
                />
              </div>

              <div className="revision-modal-actions" style={{ justifyContent: "space-between" }}>
                <button
                  type="button"
                  className="toolbar-btn"
                  disabled={busy}
                  onClick={() => void onLogout()}
                >
                  Keluar dari Sesi
                </button>
                <button
                  type="submit"
                  className="revision-primary-btn"
                  disabled={busy || !currentPw || !newPw || !confirmPw}
                >
                  {busy ? "Menyimpan..." : "Simpan Password Baru"}
                </button>
              </div>
            </form>
          </div>
        )}

        {tab === "magic" && user.isAdmin && (
          <div className="revision-field" role="tabpanel">
            <form onSubmit={handleCreateMagicLink} className="revision-field">
              <div className="revision-field">
                <label htmlFor="ml-target-user" className="revision-field-label">
                  Akun Penerima Tautan
                </label>
                <select
                  id="ml-target-user"
                  className="revision-select"
                  value={targetUserId}
                  onChange={(e) => setTargetUserId(e.target.value)}
                  disabled={busy || activeUserChoices.length === 0}
                >
                  {activeUserChoices.map((u) => (
                    <option key={u.id} value={u.id}>
                      {u.displayName} (@{u.username})
                    </option>
                  ))}
                </select>
              </div>

              <div className="revision-field">
                <label htmlFor="ml-label" className="revision-field-label">
                  Label Sesi (opsional)
                </label>
                <input
                  id="ml-label"
                  type="text"
                  className="revision-input"
                  value={linkLabel}
                  onChange={(e) => setLinkLabel(e.target.value)}
                  placeholder="Contoh: Bimbingan Proposal Bab I-IV"
                  disabled={busy}
                />
              </div>

              <div className="revision-filters">
                <div className="revision-field">
                  <label htmlFor="ml-days" className="revision-field-label">
                    Masa Berlaku
                  </label>
                  <select
                    id="ml-days"
                    className="revision-select"
                    value={expiresDays}
                    onChange={(e) => setExpiresDays(Number(e.target.value))}
                    disabled={busy}
                  >
                    <option value={3}>3 hari</option>
                    <option value={7}>7 hari</option>
                    <option value={14}>14 hari</option>
                    <option value={30}>30 hari</option>
                  </select>
                </div>

                <div className="revision-field">
                  <label htmlFor="ml-uses" className="revision-field-label">
                    Batas Pemakaian
                  </label>
                  <select
                    id="ml-uses"
                    className="revision-select"
                    value={maxUses}
                    onChange={(e) => setMaxUses(e.target.value)}
                    disabled={busy}
                  >
                    <option value="5">5 kali pakai</option>
                    <option value="10">10 kali pakai</option>
                    <option value="25">25 kali pakai</option>
                    <option value="0">Tanpa batas selama aktif</option>
                  </select>
                </div>
              </div>

              <button
                type="submit"
                className="revision-primary-btn"
                disabled={busy || !targetUserId}
              >
                {busy ? "Membuat Tautan..." : "Buat Tautan Login Cepat"}
              </button>
            </form>

            {generatedUrl && (
              <div className="magic-link-box" role="region" aria-label="Tautan login siap salin">
                <div className="revision-field-label">
                  Tautan siap dibagikan (hanya ditampilkan sekali):
                </div>
                <code className="magic-link-url">{generatedUrl}</code>
                <div className="revision-modal-actions">
                  <button type="button" className="revision-primary-btn" onClick={handleCopyGenerated}>
                    {copied ? "Tersalin!" : "Salin Tautan"}
                  </button>
                </div>
              </div>
            )}

            <div className="revision-field">
              <span className="revision-field-label">Daftar Tautan ({magicLinks.length})</span>
              {magicLinks.length === 0 ? (
                <p className="revision-modal-loc">Belum ada tautan login cepat yang dibuat.</p>
              ) : (
                <div className="access-item-list">
                  {magicLinks.map((lnk) => {
                    const isExpired = new Date(lnk.expiresAt).getTime() <= Date.now();
                    const isExhausted = lnk.maxUses !== null && lnk.useCount >= lnk.maxUses;
                    const isInactive = Boolean(lnk.revokedAt) || isExpired || isExhausted;
                    const statusText = lnk.revokedAt
                      ? "Dicabut"
                      : isExpired
                        ? "Kedaluwarsa"
                        : isExhausted
                          ? "Kuota Habis"
                          : "Aktif";
                    return (
                      <div key={lnk.id} className="access-item-row">
                        <div>
                          <div className="access-item-title">
                            {lnk.displayName} (@{lnk.username})
                            {lnk.label ? ` - ${lnk.label}` : ""}
                          </div>
                          <div className="revision-card-meta">
                            Status: {statusText} | Dipakai: {lnk.useCount}
                            {lnk.maxUses !== null ? `/${lnk.maxUses}` : ""} | Berlaku s.d.{" "}
                            {formatShortDate(lnk.expiresAt)}
                          </div>
                        </div>
                        {!isInactive && (
                          <button
                            type="button"
                            className="pdf-ctrl-btn"
                            disabled={busy}
                            onClick={() => void handleRevokeLink(lnk.id)}
                          >
                            Cabut
                          </button>
                        )}
                      </div>
                    );
                  })}
                </div>
              )}
            </div>
          </div>
        )}

        {tab === "users" && user.isAdmin && (
          <div className="revision-field" role="tabpanel">
            <div className="access-item-list">
              {users.map((u) => (
                <div key={u.id} className="access-item-card">
                  <div className="access-item-row">
                    <div>
                      <div className="access-item-title">
                        {u.displayName} (@{u.username})
                      </div>
                      <div className="revision-card-meta">
                        {getRoleLabel(u.role, u.isAdmin)} | {u.active ? "Aktif" : "Nonaktif"}
                      </div>
                    </div>
                    <div className="snapshot-banner-actions">
                      <button
                        type="button"
                        className="pdf-ctrl-btn"
                        disabled={busy}
                        onClick={() => {
                          setResetUserId(resetUserId === u.id ? null : u.id);
                          setResetPwValue("");
                        }}
                      >
                        Reset Password
                      </button>
                      {u.id !== user.id && (
                        <button
                          type="button"
                          className="pdf-ctrl-btn"
                          disabled={busy}
                          onClick={() => void handleToggleUserActive(u)}
                        >
                          {u.active ? "Nonaktifkan" : "Aktifkan"}
                        </button>
                      )}
                    </div>
                  </div>
                  {resetUserId === u.id && (
                    <div className="revision-field" style={{ marginTop: "8px" }}>
                      <div style={{ display: "flex", gap: "8px", flexWrap: "wrap" }}>
                        <input
                          type="password"
                          className="revision-input"
                          style={{ flex: "1 1 180px" }}
                          value={resetPwValue}
                          onChange={(e) => setResetPwValue(e.target.value)}
                          placeholder="Password baru (min. 8 karakter)"
                          minLength={8}
                        />
                        <button
                          type="button"
                          className="revision-primary-btn"
                          disabled={busy || resetPwValue.length < 8}
                          onClick={() => void handleSaveResetPassword(u.id)}
                        >
                          Simpan
                        </button>
                      </div>
                    </div>
                  )}
                </div>
              ))}
            </div>

            <form onSubmit={handleCreateUser} className="revision-field access-subform">
              <span className="revision-field-label">Tambah Akun Baru (Dosen / Penguji)</span>
              <div className="revision-filters">
                <input
                  type="text"
                  className="revision-input"
                  value={newUsername}
                  onChange={(e) => setNewUsername(e.target.value)}
                  placeholder="Username (mis. dospem2)"
                  required
                />
                <input
                  type="text"
                  className="revision-input"
                  value={newDisplayName}
                  onChange={(e) => setNewDisplayName(e.target.value)}
                  placeholder="Nama tampil (mis. Pak ...)"
                  required
                />
              </div>
              <div className="revision-filters">
                <select
                  className="revision-select"
                  value={newRole}
                  onChange={(e) => setNewRole(e.target.value as UserRole)}
                >
                  <option value="supervisor">Dosen Pembimbing / Penguji</option>
                  <option value="student">Mahasiswa</option>
                </select>
                <input
                  type="password"
                  className="revision-input"
                  value={newUserPassword}
                  onChange={(e) => setNewUserPassword(e.target.value)}
                  placeholder="Password awal (min. 8 karakter)"
                  minLength={8}
                  required
                />
              </div>
              <button
                type="submit"
                className="revision-primary-btn"
                disabled={busy || !newUsername.trim() || !newDisplayName.trim() || newUserPassword.length < 8}
              >
                Tambah Akun
              </button>
            </form>
          </div>
        )}
      </div>
    </div>
  );
};
