"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { Download, ShieldCheck, Trash2 } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { RequireAuth } from "@/components/RequireAuth";
import { api } from "@/lib/api";
import type { DataExport, PrivacyInfo, User } from "@/lib/types";

export default function MyDataPage() {
  const [info, setInfo] = useState<PrivacyInfo | null>(null);
  const [user, setUser] = useState<User | null>(null);
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api<PrivacyInfo>("/privacy/info").then(setInfo).catch(() => null);
    api<User>("/auth/me").then(setUser).catch(() => null);
  }, []);

  async function exportData() {
    setBusy(true);
    setMessage("");
    try {
      const data = await api<DataExport>("/privacy/me/export");
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = `meus-dados-${new Date().toISOString().slice(0, 10)}.json`;
      link.click();
      URL.revokeObjectURL(url);
      setMessage("Exportação concluída — o arquivo foi baixado.");
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Falha ao exportar dados.");
    } finally {
      setBusy(false);
    }
  }

  async function giveConsent() {
    if (!info) return;
    setBusy(true);
    setMessage("");
    try {
      const updated = await api<User>("/privacy/consent", {
        method: "POST",
        body: JSON.stringify({ policy_version: info.privacy_policy_version })
      });
      setUser(updated);
      setMessage("Consentimento registrado.");
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Falha ao registrar consentimento.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <RequireAuth>
      <AppShell title="Meus Dados" subtitle="Exercício dos direitos do titular (LGPD - Art. 18).">
        <div className="grid" style={{ maxWidth: 720 }}>
          <section className="card">
            <h2><ShieldCheck size={18} style={{ verticalAlign: "-3px" }} /> Consentimento</h2>
            <p>
              Política de privacidade vigente: <strong>v{info?.privacy_policy_version || "1.0"}</strong>.{" "}
              <Link href="/privacidade">Ler política</Link>.
            </p>
            <p>
              {user?.consent_given_at
                ? `Consentimento registrado em ${new Date(user.consent_given_at).toLocaleString("pt-BR")} (v${user.privacy_policy_version || "?"}).`
                : "Você ainda não registrou o aceite da versão vigente."}
            </p>
            <button className="button" type="button" disabled={busy} onClick={giveConsent}>
              Registrar consentimento
            </button>
          </section>

          <section className="card">
            <h2><Download size={18} style={{ verticalAlign: "-3px" }} /> Acesso e portabilidade</h2>
            <p>Baixe uma cópia legível de todos os seus dados pessoais tratados na plataforma.</p>
            <button className="button" type="button" disabled={busy} onClick={exportData}>
              <Download size={16} /> Exportar meus dados
            </button>
          </section>

          <section className="card">
            <h2><Trash2 size={18} style={{ verticalAlign: "-3px" }} /> Eliminação / anonimização</h2>
            <p>
              Para solicitar a eliminação ou anonimização dos seus dados, entre em contato com o
              Encarregado de Dados (DPO):{" "}
              <a href={`mailto:${info?.dpo_email || "privacidade@apexengenharia.com.br"}`}>
                {info?.dpo_email || "privacidade@apexengenharia.com.br"}
              </a>
              . Registros vinculados a laudos técnicos são preservados por obrigação legal e têm os
              dados pessoais anonimizados (Art. 16).
            </p>
          </section>

          {message ? <p className="page-subtitle">{message}</p> : null}
        </div>
      </AppShell>
    </RequireAuth>
  );
}
