import Link from "next/link";

export function PageTabs({
  active,
  admin = false,
}: {
  active: string;
  admin?: boolean;
}) {
  return (
    <div className="page-navigation">
      <nav className="page-tabs" aria-label="Navegação principal">
        {[
          ["/mapa", "Mapa"],
          ["/ocorrencias", "Lista de Ocorrências"],
          ["/estatisticas", "Estatísticas"],
          ["/conta", "Gerenciar conta"],
        ].map(([href, label]) => (
          <Link
            key={href}
            href={href}
            prefetch={href === "/estatisticas" ? false : undefined}
            aria-current={active === href ? "page" : undefined}
          >
            {label}
          </Link>
        ))}
      </nav>
      {admin && (
        <nav className="page-tabs admin-tabs" aria-label="Administração">
          <Link
            href="/administracao/usuarios"
            aria-current={active === "/administracao/usuarios" ? "page" : undefined}
          >
            Gerenciamento de Usuários
          </Link>
          <Link
            href="/administracao/regioes"
            aria-current={active === "/administracao/regioes" ? "page" : undefined}
          >
            Regiões Habilitadas
          </Link>
        </nav>
      )}
    </div>
  );
}
