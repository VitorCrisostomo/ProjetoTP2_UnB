"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const pages = [
  ["/mapa", "Mapa"],
  ["/ocorrencias", "Lista de Ocorrências"],
  ["/estatisticas", "Estatísticas"],
  ["/acompanhamentos", "Acompanhadas"],
  ["/conta", "Gerenciar conta"],
];
const adminPages = [
  ["/administracao/usuarios", "Gerenciamento de Usuários"],
  ["/administracao/regioes", "Regiões Habilitadas"],
  ["/administracao/relatorio", "Relatório"],
];

function Tabs({
  label,
  links,
  className,
}: {
  label: string;
  links: string[][];
  className: string;
}) {
  const current = usePathname();
  return (
    <nav className={className} aria-label={label}>
      {links.map(([href, text]) => (
        <Link
          key={href}
          href={href}
          aria-current={current === href ? "page" : undefined}
        >
          {text}
        </Link>
      ))}
    </nav>
  );
}

/**
 * Abas de navegação exibidas na barra superior; as de administração só
 * aparecem para administradores.
 */
export function PageTabs({ admin }: { admin: boolean }) {
  return (
    <div className="navigation">
      <Tabs label="Navegação principal" links={pages} className="tabs" />
      {admin && (
        <Tabs label="Administração" links={adminPages} className="tabs admin" />
      )}
    </div>
  );
}
