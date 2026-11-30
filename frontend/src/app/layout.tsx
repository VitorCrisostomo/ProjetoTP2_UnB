import type { Metadata } from "next";
import type { ReactNode } from "react";
import Link from "next/link";
import { logout } from "@/features/conta/auth-actions";
import { readSession } from "@/features/conta/session";
import { NotificationBell } from "@/features/conta/components/notification-bell";
import "./globals.css";

export const metadata: Metadata = {
  title: "Sistema de ocorrências | TP2 UnB",
  description: "Projeto de Técnicas de Programação 2 da Universidade de Brasília.",
};

export default async function RootLayout({
  children,
}: Readonly<{ children: ReactNode }>) {
  const account = await readSession();
  return (
    <html lang="pt-BR">
      <body>
        <header className="site-header">
          <Link href="/mapa">TP2 UnB</Link>
          {account ? (
            <div className="site-session">
              <span>{account.nome}</span>
              <NotificationBell key={account.id} accountId={account.id} />
              <form action={logout}>
                <button type="submit">Sair</button>
              </form>
            </div>
          ) : (
            <Link href="/login">Entrar</Link>
          )}
        </header>
        {children}
      </body>
    </html>
  );
}
