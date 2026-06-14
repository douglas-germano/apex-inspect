"use client";

import { useEffect, useState } from "react";
import { Pencil, Plus, UserX } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { Badge } from "@/components/Badge";
import { EntityModal } from "@/components/EntityModal";
import { type FieldDef } from "@/components/EntityForm";
import { RequireAuth } from "@/components/RequireAuth";
import { api } from "@/lib/api";
import type { Company, User } from "@/lib/types";

export default function UsersPage() {
  const [items, setItems] = useState<User[]>([]);
  const [companies, setCompanies] = useState<Company[]>([]);
  const [modalOpen, setModalOpen] = useState(false);
  const [editing, setEditing] = useState<User | null>(null);
  const load = () => api<User[]>("/users").then(setItems);

  useEffect(() => {
    load();
    api<Company[]>("/companies").then(setCompanies);
  }, []);

  const fields: FieldDef[] = [
    { name: "name", label: "Nome", required: true },
    { name: "email", label: "E-mail", required: true },
    { name: "password", label: editing ? "Nova senha" : "Senha", required: !editing },
    { name: "role", label: "Perfil", type: "select", required: true, options: ["admin", "engenheiro", "tecnico", "cliente"].map((role) => ({ label: role, value: role })) },
    { name: "company_id", label: "Empresa cliente", type: "select", options: companies.map((item) => ({ label: item.legal_name, value: item.id })) }
  ];

  function openCreate() {
    setEditing(null);
    setModalOpen(true);
  }

  function openEdit(item: User) {
    setEditing(item);
    setModalOpen(true);
  }

  async function anonymize(item: User) {
    const ok = window.confirm(
      `Anonimizar "${item.name}"? Esta ação atende ao direito de eliminação (LGPD Art. 18) e é irreversível. ` +
        "Os dados pessoais serão removidos; registros de laudos vinculados são preservados de forma anonimizada."
    );
    if (!ok) return;
    await api(`/privacy/users/${item.id}/anonymize`, { method: "POST" });
    await load();
  }

  return (
    <RequireAuth>
      <AppShell title="Usuários" subtitle="Perfis de acesso operacional e portal do cliente.">
        <div className="grid">
          <div className="toolbar">
            <div />
            <button className="button" type="button" onClick={openCreate}>
              <Plus size={16} />
              Novo usuário
            </button>
          </div>
          <div className="table-wrap">
            <table>
              <thead><tr><th>Nome</th><th>E-mail</th><th>Perfil</th><th>Empresa</th><th>Ações</th></tr></thead>
              <tbody>{items.map((item) => <tr key={item.id}><td>{item.name}</td><td>{item.email}</td><td><Badge value={item.role} /></td><td>{item.company_id || "-"}</td><td style={{ display: "flex", gap: 8 }}><button className="button secondary" type="button" onClick={() => openEdit(item)} disabled={!!item.anonymized_at}><Pencil size={15} />Editar</button>{item.anonymized_at ? <Badge value="anonimizado" /> : <button className="button secondary" type="button" onClick={() => anonymize(item)} title="Anonimizar (LGPD Art. 18)"><UserX size={15} />Anonimizar</button>}</td></tr>)}</tbody>
            </table>
          </div>
        </div>
        <EntityModal
          open={modalOpen}
          title={editing ? "Editar usuário" : "Criar usuário"}
          description={editing ? "Atualize perfil, vínculo com empresa ou senha quando necessário." : "Defina o perfil de acesso e vínculo opcional com empresa cliente."}
          fields={fields}
          initial={editing ? { ...editing, password: "" } : { is_active: true }}
          submitLabel={editing ? "Salvar alterações" : "Criar usuário"}
          onClose={() => setModalOpen(false)}
          onSubmit={async (data) => {
            const payload = { ...data };
            if (editing && !payload.password) delete payload.password;
            if (editing) {
              await api(`/users/${editing.id}`, { method: "PATCH", body: JSON.stringify(payload) });
            } else {
              await api("/users", { method: "POST", body: JSON.stringify(payload) });
            }
            await load();
          }}
        />
      </AppShell>
    </RequireAuth>
  );
}
