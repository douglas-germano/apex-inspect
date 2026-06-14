"use client";

import Link from "next/link";
import { useState } from "react";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
const API_PREFIX = "/api/v1";

export default function LoginPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  async function login(event: React.FormEvent) {
    event.preventDefault();
    setError("");
    try {
      const response = await fetch(`${API_URL}${API_PREFIX}/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password })
      });
      const data = await response.json().catch(() => ({ detail: "Resposta inválida da API" }));
      if (!response.ok) {
        setError(data.detail || "Falha no login");
        return;
      }
      localStorage.setItem("apex_token", data.access_token);
      localStorage.setItem("apex_user", JSON.stringify(data.user));
      window.location.href = "/dashboard";
    } catch {
      setError(`Não foi possível conectar à API em ${API_URL}. Verifique se o backend está rodando.`);
    }
  }

  return (
    <main className="login-page">
      <form className="login-panel" onSubmit={login}>
        <h1 className="page-title">Apex Inspect</h1>
        <p className="page-subtitle">Acesso operacional para inspeções, laudos e conformidade.</p>
        <div className="field">
          <label>E-mail</label>
          <input value={email} onChange={(event) => setEmail(event.target.value)} type="email" required />
        </div>
        <div className="field" style={{ marginTop: 12 }}>
          <label>Senha</label>
          <input value={password} onChange={(event) => setPassword(event.target.value)} type="password" required />
        </div>
        {error ? <p className="error">{error}</p> : null}
        <button className="button" style={{ marginTop: 18, width: "100%", justifyContent: "center" }}>Entrar</button>
        <p className="page-subtitle" style={{ marginTop: 18, fontSize: 12 }}>
          Ao acessar, você concorda com o tratamento dos seus dados pessoais conforme a{" "}
          <Link href="/privacidade">Política de Privacidade</Link> (LGPD - Lei 13.709/2018).
        </p>
      </form>
    </main>
  );
}
