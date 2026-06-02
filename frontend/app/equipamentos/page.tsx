"use client";

import { useEffect, useMemo, useState } from "react";
import { Pencil, Plus } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { Badge } from "@/components/Badge";
import { EntityModal } from "@/components/EntityModal";
import { type FieldDef } from "@/components/EntityForm";
import { RequireAuth } from "@/components/RequireAuth";
import { api } from "@/lib/api";
import type { Company, Equipment } from "@/lib/types";

const types = ["munck", "ponte_rolante", "empilhadeira", "compressor", "vaso_pressao", "caldeira", "maquina_nr12", "spda", "outro"];

export default function EquipmentPage() {
  const [items, setItems] = useState<Equipment[]>([]);
  const [companies, setCompanies] = useState<Company[]>([]);
  const [modalOpen, setModalOpen] = useState(false);
  const [editing, setEditing] = useState<Equipment | null>(null);
  const load = () => api<Equipment[]>("/equipment").then(setItems);

  useEffect(() => {
    load();
    api<Company[]>("/companies").then(setCompanies);
  }, []);

  const fields: FieldDef[] = useMemo(() => [
    { name: "company_id", label: "Empresa", type: "select", required: true, options: companies.map((item) => ({ label: item.legal_name, value: item.id })) },
    { name: "type", label: "Tipo", type: "select", required: true, options: types.map((type) => ({ label: type.replaceAll("_", " "), value: type })) },
    { name: "name", label: "Nome", required: true },
    { name: "manufacturer", label: "Fabricante" },
    { name: "model", label: "Modelo" },
    { name: "serial_number", label: "Número de série" },
    { name: "asset_tag", label: "Patrimônio" },
    { name: "location", label: "Localização" },
    { name: "capacity", label: "Capacidade" },
    { name: "manufacture_year", label: "Ano de fabricação", type: "number" },
    { name: "applicable_standard", label: "Norma aplicável" },
    { name: "inspection_periodicity_months", label: "Periodicidade em meses", type: "number" },
    { name: "last_inspection_date", label: "Última inspeção", type: "date" }
  ], [companies]);

  function openCreate() {
    setEditing(null);
    setModalOpen(true);
  }

  function openEdit(item: Equipment) {
    setEditing(item);
    setModalOpen(true);
  }

  return (
    <RequireAuth>
      <AppShell title="Equipamentos" subtitle="Inventário técnico e controle de vencimentos.">
        <div className="grid">
          <div className="toolbar">
            <div />
            <button className="button" type="button" onClick={openCreate}>
              <Plus size={16} />
              Novo equipamento
            </button>
          </div>
          <div className="table-wrap">
            <table>
              <thead><tr><th>Equipamento</th><th>Empresa</th><th>Tipo</th><th>Norma</th><th>Próxima inspeção</th><th>Status</th><th>Ações</th></tr></thead>
              <tbody>{items.map((item) => <tr key={item.id}><td>{item.name}</td><td>{item.company_name || "-"}</td><td>{item.type}</td><td>{item.applicable_standard || "-"}</td><td>{item.next_inspection_date || "-"}</td><td><Badge value={item.status} /></td><td><button className="button secondary" type="button" onClick={() => openEdit(item)}><Pencil size={15} />Editar</button></td></tr>)}</tbody>
            </table>
          </div>
        </div>
        <EntityModal
          open={modalOpen}
          title={editing ? "Editar equipamento" : "Cadastrar equipamento"}
          description="Dados técnicos, norma aplicável e periodicidade de inspeção."
          fields={fields}
          initial={editing || { inspection_periodicity_months: 12 }}
          submitLabel={editing ? "Salvar alterações" : "Cadastrar equipamento"}
          onClose={() => setModalOpen(false)}
          onSubmit={async (data) => {
            if (editing) {
              await api(`/equipment/${editing.id}`, { method: "PATCH", body: JSON.stringify(data) });
            } else {
              await api("/equipment", { method: "POST", body: JSON.stringify(data) });
            }
            await load();
          }}
        />
      </AppShell>
    </RequireAuth>
  );
}
