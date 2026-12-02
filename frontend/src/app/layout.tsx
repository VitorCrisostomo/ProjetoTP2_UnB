import type { Metadata } from "next";
import type { ReactNode } from "react";
import Link from "next/link";
import { PageTabs } from "@/components/page-tabs";
import { logout } from "@/features/conta/actions";
import { NotificationBell } from "@/features/conta/components/notification-bell";
import { readSession } from "@/features/conta/data";
import "./globals.css";

export const metadata: Metadata = {
  title: "Sistema de registro de ocorrência",
  description: "Projeto de Técnicas de Programação 2 da Universidade de Brasília.",
};

export default async function RootLayout({
  children,
}: Readonly<{ children: ReactNode }>) {
  const account = await readSession();
  return (
    <html lang="pt-BR">
      <body>
        <header className="topbar">
          <Link className="brand" href="/mapa">
            Sistema de registro de ocorrência
          </Link>
          <PageTabs admin={account?.papel === "administrador"} />
          {account ? (
            <div className="account">
              <span>{account.nome}</span>
              <NotificationBell key={account.id} accountId={account.id} />
              <form action={logout}>
                <button type="submit">Sair</button>
              </form>
            </div>
          ) : (
            <div className="account">
              <Link href="/login">Entrar</Link>
            </div>
          )}
        </header>
        {children}
      </body>
    </html>
  );
}
