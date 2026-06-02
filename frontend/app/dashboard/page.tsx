"use client";

import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { Badge } from "@/components/Badge";
import { MetricCard } from "@/components/MetricCard";
import { RequireAuth } from "@/components/RequireAuth";
import { api } from "@/lib/api";
import type { Dashboard } from "@/lib/types";

export default function DashboardPage() {
  const [data, setData] = useState<Dashboard | null>(null);

  useEffect(() => {
    api<Dashboard>("/dashboard").then(setData);
  }, []);

  return (
    <RequireAuth>
      <AppShell title="Dashboard" subtitle="Visão operacional de conformidade e vencimentos.">
        {data ? (
          <div className="grid">
            <div className="grid cols-4">
              <MetricCard label="Empresas" value={data.total_companies} />
              <MetricCard label="Equipamentos" value={data.total_equipment} />
              <MetricCard label="Vencidos" value={data.overdue_inspections} />
              <MetricCard label="Vencendo em 30 dias" value={data.due_next_30_days} />
            </div>
            <div className="grid cols-2">
              <div className="card">
                <h2>Status dos equipamentos</h2>
                <div className="status-bars">
                  {data.equipment_status.map((item) => {
                    const max = Math.max(...data.equipment_status.map((status) => status.total), 1);
                    return (
                      <div className="bar" key={item.status}>
                        <Badge value={item.status} />
                        <div className="bar-fill" style={{ width: `${(item.total / max) * 100}%` }} />
                        <strong>{item.total}</strong>
                      </div>
                    );
                  })}
                </div>
              </div>
              <MetricCard label="Laudos emitidos no mês" value={data.reports_issued_this_month} />
            </div>
            <div className="table-wrap">
              <table>
                <thead><tr><th>Equipamento</th><th>Empresa</th><th>Próxima inspeção</th><th>Status</th></tr></thead>
                <tbody>
                  {data.upcoming_due.map((item) => (
                    <tr key={item.equipment_id}>
                      <td>{item.equipment_name}</td>
                      <td>{item.company_name}</td>
                      <td>{item.next_inspection_date || "-"}</td>
                      <td><Badge value={item.status} /></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        ) : null}
      </AppShell>
    </RequireAuth>
  );
}
