"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import type { PrivacyInfo } from "@/lib/types";

export default function PrivacyPolicyPage() {
  const [info, setInfo] = useState<PrivacyInfo | null>(null);

  useEffect(() => {
    api<PrivacyInfo>("/privacy/info").catch(() => null).then((data) => setInfo(data));
  }, []);

  return (
    <main className="login-page" style={{ alignItems: "flex-start", padding: "48px 16px" }}>
      <article className="login-panel" style={{ maxWidth: 760, lineHeight: 1.6 }}>
        <h1 className="page-title">Política de Privacidade</h1>
        <p className="page-subtitle">
          Tratamento de dados pessoais no Apex Inspect, em conformidade com a Lei Geral de
          Proteção de Dados (Lei nº 13.709/2018 — LGPD).
        </p>

        <h2 style={{ marginTop: 24 }}>1. Controlador</h2>
        <p>{info?.controller || "Apex Engenharia"} é o controlador dos dados pessoais tratados nesta plataforma.</p>

        <h2 style={{ marginTop: 20 }}>2. Encarregado pelo Tratamento (DPO)</h2>
        <p>
          {info?.dpo_name || "Encarregado de Dados"} — contato:{" "}
          <a href={`mailto:${info?.dpo_email || "privacidade@apexengenharia.com.br"}`}>
            {info?.dpo_email || "privacidade@apexengenharia.com.br"}
          </a>
        </p>

        <h2 style={{ marginTop: 20 }}>3. Dados tratados</h2>
        <p>
          Dados cadastrais de usuários (nome, e-mail, perfil de acesso), dados de contato de
          empresas clientes e responsáveis técnicos, e registros de inspeções e laudos que
          identificam os profissionais responsáveis.
        </p>

        <h2 style={{ marginTop: 20 }}>4. Finalidade</h2>
        <p>{info?.purpose || "Gestão de inspeções técnicas, emissão de laudos e controle de acesso ao sistema."}</p>

        <h2 style={{ marginTop: 20 }}>5. Base legal</h2>
        <p>{info?.legal_basis || "Execução de contrato e cumprimento de obrigação legal/regulatória (Art. 7, II e V)."}</p>

        <h2 style={{ marginTop: 20 }}>6. Retenção</h2>
        <p>
          Dados cadastrais são mantidos por até {info?.retention_months ?? 60} meses após a
          inatividade, podendo ser anonimizados em seguida. Laudos técnicos são retidos pelo prazo
          de guarda legal aplicável e, quando necessário, têm seus dados pessoais anonimizados (Art. 16).
        </p>

        <h2 style={{ marginTop: 20 }}>7. Seus direitos (Art. 18)</h2>
        <ul style={{ paddingLeft: 18 }}>
          {(info?.rights || [
            "Confirmação e acesso aos dados",
            "Correção de dados desatualizados",
            "Anonimização, bloqueio ou eliminação",
            "Portabilidade dos dados",
            "Revogação do consentimento"
          ]).map((right) => (
            <li key={right}>{right}</li>
          ))}
        </ul>
        <p>
          Usuários autenticados podem exercer os direitos de acesso, portabilidade e eliminação
          diretamente em <Link href="/meus-dados">Meus Dados</Link>. Demais solicitações podem ser
          enviadas ao Encarregado.
        </p>

        <h2 style={{ marginTop: 20 }}>8. Segurança</h2>
        <p>
          Adotamos medidas técnicas e administrativas de proteção: criptografia de senhas,
          autenticação por token, controle de acesso por perfil, cabeçalhos de segurança e registro
          de operações (logs de auditoria) para rastreabilidade.
        </p>

        <p className="page-subtitle" style={{ marginTop: 24, fontSize: 12 }}>
          Versão {info?.privacy_policy_version || "1.0"} — <Link href="/login">Voltar ao login</Link>
        </p>
      </article>
    </main>
  );
}
