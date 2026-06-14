"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Building2, ClipboardCheck, FileText, Gauge, Lock, LogOut, PackageSearch, ShieldCheck, UserCog, Users } from "lucide-react";
import { getStoredUser, logout } from "@/lib/api";
import { useClientReady } from "@/lib/browser";

const nav = [
  { href: "/dashboard", label: "Dashboard", icon: Gauge },
  { href: "/empresas", label: "Empresas", icon: Building2 },
  { href: "/equipamentos", label: "Equipamentos", icon: PackageSearch },
  { href: "/inspecoes", label: "Inspeções", icon: ClipboardCheck },
  { href: "/laudos", label: "Laudos", icon: FileText },
  { href: "/portal-cliente", label: "Portal Cliente", icon: ShieldCheck },
  { href: "/meus-dados", label: "Meus Dados", icon: UserCog },
  { href: "/usuarios", label: "Usuários", icon: Users }
];

export function AppShell({ children, title, subtitle }: { children: React.ReactNode; title: string; subtitle?: string }) {
  const pathname = usePathname();
  const clientReady = useClientReady();
  const user = clientReady ? getStoredUser() : null;
  const visibleNav = nav.filter((item) => item.href !== "/usuarios" || user?.role === "admin");

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div>
          <div className="brand">
            <span className="brand-mark">A</span>
            <span>
              Apex Inspect
              <small>Engenharia Mecânica</small>
            </span>
          </div>
          <nav className="nav">
            {visibleNav.map((item) => {
              const Icon = item.icon;
              return (
                <Link key={item.href} href={item.href} className={pathname === item.href ? "active" : ""}>
                  <Icon size={18} />
                  {item.label}
                </Link>
              );
            })}
          </nav>
        </div>
        <div className="sidebar-footer">
          {user ? (
            <div className="sidebar-user">
              <span>{user.name}</span>
              <small>{user.role}</small>
            </div>
          ) : null}
          <Link href="/privacidade" className="sidebar-privacy" title="Política de Privacidade (LGPD)">
            <Lock size={15} />
            Privacidade
          </Link>
          <button className="sidebar-logout" onClick={logout} title="Sair">
            <LogOut size={17} />
            Sair
          </button>
        </div>
      </aside>
      <main className="main">
        <header className="header">
          <div>
            <h1 className="page-title">{title}</h1>
            {subtitle ? <p className="page-subtitle">{subtitle}</p> : null}
          </div>
        </header>
        <section className="content">{children}</section>
      </main>
    </div>
  );
}
