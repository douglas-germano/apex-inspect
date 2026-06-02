"use client";

import { useEffect, useMemo, useState } from "react";
import { FileText, Pencil, Plus } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { Badge } from "@/components/Badge";
import { EntityModal } from "@/components/EntityModal";
import { type FieldDef } from "@/components/EntityForm";
import { RequireAuth } from "@/components/RequireAuth";
import { api, getStoredUser } from "@/lib/api";
import type { Company, Equipment, Inspection } from "@/lib/types";

export default function InspectionsPage() {
  const [items, setItems] = useState<Inspection[]>([]);
  const [companies, setCompanies] = useState<Company[]>([]);
  const [equipment, setEquipment] = useState<Equipment[]>([]);
  const [modalOpen, setModalOpen] = useState(false);
  const [editing, setEditing] = useState<Inspection | null>(null);
  const user = getStoredUser();
  const load = () => api<Inspection[]>("/inspections").then(setItems);

  useEffect(() => {
    load();
    api<Company[]>("/companies").then(setCompanies);
    api<Equipment[]>("/equipment").then(setEquipment);
  }, []);

  const fields: FieldDef[] = useMemo(() => [
    { name: "company_id", label: "Empresa", type: "select", required: true, options: companies.map((item) => ({ label: item.legal_name, value: item.id })) },
    { name: "equipment_id", label: "Equipamento", type: "select", required: true, options: equipment.map((item) => ({ label: item.name, value: item.id })) },
    { name: "inspection_type", label: "Tipo de inspeção", required: true },
    { name: "inspection_date", label: "Data", type: "date", required: true },
    { name: "conclusion", label: "Conclusão", type: "select", options: ["aprovado", "aprovado_com_restricoes", "reprovado"].map((value) => ({ label: value.replaceAll("_", " "), value })) },
    { name: "art_number", label: "ART" },
    { name: "technical_description", label: "Descrição técnica", type: "textarea", full: true },
    { name: "non_conformities", label: "Não conformidades", type: "textarea", full: true },
    { name: "recommendations", label: "Recomendações", type: "textarea", full: true }
  ], [companies, equipment]);

  function openCreate() {
    setEditing(null);
    setModalOpen(true);
  }

  function openEdit(item: Inspection) {
    setEditing(item);
    setModalOpen(true);
  }

  async function finalize(id: number) {
    await api(`/inspections/${id}/finalize`, { method: "POST" });
    await load();
  }

  async function generate(id: number) {
    await api(`/reports/generate/${id}`, { method: "POST" });
    window.location.href = "/laudos";
  }

  return (
    <RequireAuth>
      <AppShell title="Inspeções" subtitle="Registro técnico, revisão e finalização de inspeções.">
        <div className="grid">
          <div className="toolbar">
            <div />
            <button className="button" type="button" onClick={openCreate}>
              <Plus size={16} />
              Nova inspeção
            </button>
          </div>
          <div className="table-wrap">
            <table>
              <thead><tr><th>Data</th><th>Equipamento</th><th>Empresa</th><th>Conclusão</th><th>Status</th><th>Ações</th></tr></thead>
              <tbody>
                {items.map((item) => (
                  <tr key={item.id}>
                    <td>{item.inspection_date}</td>
                    <td>{item.equipment_name || item.equipment_id}</td>
                    <td>{item.company_name || item.company_id}</td>
                    <td><Badge value={item.conclusion} /></td>
                    <td><Badge value={item.status} /></td>
                    <td style={{ display: "flex", gap: 8 }}>
                      {item.status !== "finalizado" ? <button className="button secondary" type="button" onClick={() => openEdit(item)}><Pencil size={15} />Editar</button> : null}
                      {item.status !== "finalizado" ? <button className="button secondary" onClick={() => finalize(item.id)}>Finalizar</button> : null}
                      {item.status === "finalizado" ? <button className="button" onClick={() => generate(item.id)}><FileText size={16} />Gerar PDF</button> : null}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
        <EntityModal
          open={modalOpen}
          title={editing ? "Editar inspeção" : "Criar inspeção"}
          description="Registro técnico da inspeção, conclusão e recomendações."
          fields={fields}
          initial={editing || { inspection_date: new Date().toISOString().slice(0, 10), inspector_id: user?.id, status: "rascunho" }}
          submitLabel={editing ? "Salvar alterações" : "Criar inspeção"}
          onClose={() => setModalOpen(false)}
          onSubmit={async (data) => {
            const payload = editing ? data : { ...data, inspector_id: user?.id, status: "rascunho" };
            if (editing) {
              await api(`/inspections/${editing.id}`, { method: "PATCH", body: JSON.stringify(payload) });
            } else {
              await api("/inspections", { method: "POST", body: JSON.stringify(payload) });
            }
            await load();
          }}
        />
      </AppShell>
    </RequireAuth>
  );
}
