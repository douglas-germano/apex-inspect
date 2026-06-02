"use client";

import { Save } from "lucide-react";
import { useState } from "react";

export type FieldDef = {
  name: string;
  label: string;
  type?: "text" | "number" | "date" | "textarea" | "select";
  options?: { label: string; value: string | number }[];
  full?: boolean;
  required?: boolean;
};

export function EntityForm({
  fields,
  initial,
  submitLabel,
  onSubmit,
  onCancel,
  embedded = false
}: {
  fields: FieldDef[];
  initial?: Record<string, unknown>;
  submitLabel: string;
  onSubmit: (data: Record<string, unknown>) => Promise<void>;
  onCancel?: () => void;
  embedded?: boolean;
}) {
  const [values, setValues] = useState<Record<string, unknown>>(initial || {});
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  async function submit(event: React.FormEvent) {
    event.preventDefault();
    setError("");
    setSaving(true);
    try {
      await onSubmit(values);
      setValues(initial || {});
    } catch (err) {
      setError(err instanceof Error ? err.message : "Erro ao salvar");
    } finally {
      setSaving(false);
    }
  }

  return (
    <form onSubmit={submit} className={embedded ? "" : "card"}>
      <div className="form-grid">
        {fields.map((field) => (
          <div className={`field ${field.full ? "full" : ""}`} key={field.name}>
            <label>{field.label}</label>
            {field.type === "textarea" ? (
              <textarea value={String(values[field.name] || "")} onChange={(event) => setValues({ ...values, [field.name]: event.target.value })} />
            ) : field.type === "select" ? (
              <select value={String(values[field.name] || "")} onChange={(event) => setValues({ ...values, [field.name]: event.target.value })} required={field.required}>
                <option value="">Selecione</option>
                {field.options?.map((option) => <option key={String(option.value)} value={option.value}>{option.label}</option>)}
              </select>
            ) : (
              <input
                type={field.type || "text"}
                value={String(values[field.name] || "")}
                onChange={(event) => setValues({ ...values, [field.name]: field.type === "number" ? Number(event.target.value) : event.target.value })}
                required={field.required}
              />
            )}
          </div>
        ))}
      </div>
      {error ? <p className="error">{error}</p> : null}
      <div className="form-actions">
        {onCancel ? <button className="button secondary" type="button" onClick={onCancel}>Cancelar</button> : null}
        <button className="button" type="submit" disabled={saving}>
          <Save size={16} />
          {saving ? "Salvando..." : submitLabel}
        </button>
      </div>
    </form>
  );
}
