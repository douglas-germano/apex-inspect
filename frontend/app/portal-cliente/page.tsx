"use client";

import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { Badge } from "@/components/Badge";
import { MetricCard } from "@/components/MetricCard";
import { RequireAuth } from "@/components/RequireAuth";
import { api } from "@/lib/api";
import type { Dashboard, Equipment, Inspection, Report } from "@/lib/types";

export default function ClientPortalPage() {
  const [dashboard, setDashboard] = useState<Dashboard | null>(null);
  const [equipment, setEquipment] = useState<Equipment[]>([]);
  const [inspections, setInspections] = useState<Inspection[]>([]);
  const [reports, setReports] = useState<Report[]>([]);

  useEffect(() => {
    api<Dashboard>("/dashboard").then(setDashboard);
    api<Equipment[]>("/equipment").then(setEquipment);
    api<Inspection[]>("/inspections").then(setInspections);
    api<Report[]>("/reports").then(setReports);
  }, []);

  return (
    <RequireAuth>
      <AppShell title="Portal do Cliente" subtitle="Consulta de equipamentos, vencimentos, histórico e laudos.">
        <div className="grid">
          {dashboard ? (
            <div className="grid cols-4">
              <MetricCard label="Equipamentos" value={dashboard.total_equipment} />
              <MetricCard label="Vencidos" value={dashboard.overdue_inspections} />
              <MetricCard label="Vencendo em 30 dias" value={dashboard.due_next_30_days} />
              <MetricCard label="Laudos do mês" value={dashboard.reports_issued_this_month} />
            </div>
          ) : null}
          <div className="table-wrap">
            <table>
              <thead><tr><th>Equipamento</th><th>Norma</th><th>Próxima inspeção</th><th>Status</th></tr></thead>
              <tbody>{equipment.map((item) => <tr key={item.id}><td>{item.name}</td><td>{item.applicable_standard || "-"}</td><td>{item.next_inspection_date || "-"}</td><td><Badge value={item.status} /></td></tr>)}</tbody>
            </table>
          </div>
          <div className="grid cols-2">
            <div className="card">
              <h2>Histórico de inspeções</h2>
              <div className="table-wrap">
                <table><tbody>{inspections.slice(0, 6).map((item) => <tr key={item.id}><td>{item.inspection_date}</td><td>{item.equipment_name}</td><td><Badge value={item.status} /></td></tr>)}</tbody></table>
              </div>
            </div>
            <div className="card">
              <h2>Laudos disponíveis</h2>
              <div className="table-wrap">
                <table><tbody>{reports.slice(0, 6).map((item) => <tr key={item.id}><td>{item.report_number}</td><td><Badge value={item.status} /></td></tr>)}</tbody></table>
              </div>
            </div>
          </div>
        </div>
      </AppShell>
    </RequireAuth>
  );
}
