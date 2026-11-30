import Link from "next/link";
import { UserActions } from "@/features/administracao/user-actions";
import { PageTabs } from "@/components/page-tabs";
import { requireAdmin } from "@/features/administracao/admin-session";
import { loadUsers } from "@/features/administracao/load-users";

export default async function UsersPage() {
  const account = await requireAdmin();
  const users = await loadUsers();
  return (
    <main className="occurrences-page">
      <h1>Gerenciamento de Usuários</h1>
      <PageTabs active="/administracao/usuarios" admin />
      {users === null ? (
        <p className="state-message" role="alert">
          Não foi possível carregar os usuários.
        </p>
      ) : users.length === 0 ? (
        <p className="state-message">Nenhum usuário cadastrado.</p>
      ) : (
        <section
          className="occurrence-results"
          aria-label="Usuários cadastrados"
          tabIndex={0}
        >
          <ul className="occurrence-list">
            {users.map((user) => (
              <li
                className={
                  user.id === account.id
                    ? "occurrence-card own-account"
                    : "occurrence-card"
                }
                key={user.id}
              >
                <h2>
                  {user.nome}
                  {user.id === account.id && " (você)"}
                </h2>
                <p>{user.email}</p>
                <p>
                  #{user.id} ·{" "}
                  {user.papel === "administrador" ? "Administrador" : "Usuário"} ·{" "}
                  {user.restrita ? "Conta restrita" : "Conta ativa"}
                </p>
                {user.id === account.id ? (
                  <Link href="/conta">Gerenciar minha conta</Link>
                ) : (
                  <UserActions
                    id={user.id}
                    name={user.nome}
                    email={user.email}
                    restricted={user.restrita}
                  />
                )}
              </li>
            ))}
          </ul>
        </section>
      )}
    </main>
  );
}
