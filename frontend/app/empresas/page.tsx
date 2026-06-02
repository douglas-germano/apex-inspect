"use client";

import { useEffect, useState } from "react";
import { Pencil, Plus } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { EntityModal } from "@/components/EntityModal";
import { type FieldDef } from "@/components/EntityForm";
import { RequireAuth } from "@/components/RequireAuth";
import { api } from "@/lib/api";
import type { Company } from "@/lib/types";

const fields: FieldDef[] = [
  { name: "legal_name", label: "Razão social", required: true },
  { name: "trade_name", label: "Nome fantasia" },
  { name: "cnpj", label: "CNPJ" },
  { name: "responsible", label: "Responsável" },
  { name: "phone", label: "Telefone" },
  { name: "email", label: "E-mail" },
  { name: "address", label: "Endereço", full: true },
  { name: "city", label: "Cidade" },
  { name: "state", label: "Estado" },
  { name: "notes", label: "Observações", type: "textarea", full: true }
];

export default function CompaniesPage() {
  const [items, setItems] = useState<Company[]>([]);
  const [modalOpen, setModalOpen] = useState(false);
  const [editing, setEditing] = useState<Company | null>(null);
  const load = () => api<Company[]>("/companies").then(setItems);
  useEffect(() => { load(); }, []);

  function openCreate() {
    setEditing(null);
    setModalOpen(true);
  }

  function openEdit(item: Company) {
    setEditing(item);
    setModalOpen(true);
  }

  return (
    <RequireAuth>
      <AppShell title="Empresas" subtitle="Cadastro de clientes e responsáveis.">
        <div className="grid">
          <div className="toolbar">
            <div />
            <button className="button" type="button" onClick={openCreate}>
              <Plus size={16} />
              Nova empresa
            </button>
          </div>
          <div className="table-wrap">
            <table>
              <thead><tr><th>Razão social</th><th>CNPJ</th><th>Cidade/UF</th><th>Responsável</th><th>Contato</th><th>Ações</th></tr></thead>
              <tbody>{items.map((item) => <tr key={item.id}><td>{item.legal_name}</td><td>{item.cnpj || "-"}</td><td>{item.city || "-"} / {item.state || "-"}</td><td>{item.responsible || "-"}</td><td>{item.email || item.phone || "-"}</td><td><button className="button secondary" type="button" onClick={() => openEdit(item)}><Pencil size={15} />Editar</button></td></tr>)}</tbody>
            </table>
          </div>
        </div>
        <EntityModal
          open={modalOpen}
          title={editing ? "Editar empresa" : "Cadastrar empresa"}
          description="Dados cadastrais, contato e responsável técnico do cliente."
          fields={fields}
          initial={editing || {}}
          submitLabel={editing ? "Salvar alterações" : "Cadastrar empresa"}
          onClose={() => setModalOpen(false)}
          onSubmit={async (data) => {
            if (editing) {
              await api(`/companies/${editing.id}`, { method: "PATCH", body: JSON.stringify(data) });
            } else {
              await api("/companies", { method: "POST", body: JSON.stringify(data) });
            }
            await load();
          }}
        />
      </AppShell>
    </RequireAuth>
  );
}
