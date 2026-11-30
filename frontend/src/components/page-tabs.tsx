import Link from "next/link";

export function PageTabs({ active }: { active: string }) {
  return (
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
  );
}
