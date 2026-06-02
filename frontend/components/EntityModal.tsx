"use client";

import { X } from "lucide-react";
import { useEffect } from "react";
import { EntityForm, type FieldDef } from "@/components/EntityForm";

export function EntityModal({
  open,
  title,
  description,
  fields,
  initial,
  submitLabel,
  onSubmit,
  onClose
}: {
  open: boolean;
  title: string;
  description?: string;
  fields: FieldDef[];
  initial?: Record<string, unknown>;
  submitLabel: string;
  onSubmit: (data: Record<string, unknown>) => Promise<void>;
  onClose: () => void;
}) {
  useEffect(() => {
    if (!open) return;
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape") onClose();
    };
    document.addEventListener("keydown", onKeyDown);
    document.body.classList.add("modal-open");
    return () => {
      document.removeEventListener("keydown", onKeyDown);
      document.body.classList.remove("modal-open");
    };
  }, [open, onClose]);

  if (!open) return null;

  return (
    <div className="modal-backdrop" role="presentation" onMouseDown={onClose}>
      <section className="modal-panel" role="dialog" aria-modal="true" aria-labelledby="entity-modal-title" onMouseDown={(event) => event.stopPropagation()}>
        <header className="modal-header">
          <div>
            <h2 id="entity-modal-title">{title}</h2>
            {description ? <p>{description}</p> : null}
          </div>
          <button className="icon-button" type="button" onClick={onClose} aria-label="Fechar modal" title="Fechar">
            <X size={18} />
          </button>
        </header>
        <EntityForm
          key={JSON.stringify(initial || {})}
          fields={fields}
          initial={initial}
          submitLabel={submitLabel}
          onSubmit={async (data) => {
            await onSubmit(data);
            onClose();
          }}
          onCancel={onClose}
          embedded
        />
      </section>
    </div>
  );
}
