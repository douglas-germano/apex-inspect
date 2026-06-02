"use client";

import { useEffect, useState } from "react";
import { Download } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { Badge } from "@/components/Badge";
import { RequireAuth } from "@/components/RequireAuth";
import { api, downloadUrl, getToken } from "@/lib/api";
import type { Report } from "@/lib/types";

export default function ReportsPage() {
  const [items, setItems] = useState<Report[]>([]);

  useEffect(() => {
    api<Report[]>("/reports").then(setItems);
  }, []);

  async function download(report: Report) {
    const response = await fetch(downloadUrl(report.id), { headers: { Authorization: `Bearer ${getToken()}` } });
    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = `${report.report_number}.pdf`;
    anchor.click();
    URL.revokeObjectURL(url);
  }

  return (
    <RequireAuth>
      <AppShell title="Laudos" subtitle="Documentos técnicos emitidos e versionados.">
        <div className="table-wrap">
          <table>
            <thead><tr><th>Número</th><th>Versão</th><th>Emissão</th><th>Hash</th><th>Status</th><th>Ação</th></tr></thead>
            <tbody>
              {items.map((item) => (
                <tr key={item.id}>
                  <td>{item.report_number}</td>
                  <td>{item.version}</td>
                  <td>{item.issued_at ? new Date(item.issued_at).toLocaleDateString("pt-BR") : "-"}</td>
                  <td>{item.document_hash ? item.document_hash.slice(0, 16) : "-"}</td>
                  <td><Badge value={item.status} /></td>
                  <td><button className="button" onClick={() => download(item)}><Download size={16} />Baixar PDF</button></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </AppShell>
    </RequireAuth>
  );
}
