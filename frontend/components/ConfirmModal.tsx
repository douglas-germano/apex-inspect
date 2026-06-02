"use client";

export function ConfirmModal({
  open,
  title,
  message,
  onConfirm,
  onCancel
}: {
  open: boolean;
  title: string;
  message: string;
  onConfirm: () => void;
  onCancel: () => void;
}) {
  if (!open) return null;
  return (
    <div style={{ position: "fixed", inset: 0, background: "rgba(0,0,0,.35)", display: "grid", placeItems: "center", padding: 16 }}>
      <div className="card" style={{ maxWidth: 420, width: "100%" }}>
        <h2 style={{ marginTop: 0 }}>{title}</h2>
        <p className="page-subtitle">{message}</p>
        <div style={{ display: "flex", gap: 10, justifyContent: "flex-end" }}>
          <button className="button secondary" onClick={onCancel}>Cancelar</button>
          <button className="button danger" onClick={onConfirm}>Confirmar</button>
        </div>
      </div>
    </div>
  );
}
