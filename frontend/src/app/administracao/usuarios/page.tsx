import { PageTabs } from "@/components/page-tabs";
import { requireAdmin } from "@/features/administracao/admin-session";
import { loadUsers } from "@/features/administracao/load-users";

export default async function UsersPage() {
  await requireAdmin();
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
              <li className="occurrence-card" key={user.id}>
                <h2>{user.nome}</h2>
                <p>{user.email}</p>
                <p>
                  #{user.id} ·{" "}
                  {user.papel === "administrador" ? "Administrador" : "Usuário"} ·{" "}
                  {user.restrita ? "Conta restrita" : "Conta ativa"}
                </p>
              </li>
            ))}
          </ul>
        </section>
      )}
    </main>
  );
}
