import Link from "next/link";
import { UserActions } from "@/features/administracao/components/user-actions";
import { loadUsers, requireAdmin } from "@/features/administracao/data";

export default async function UsersPage() {
  const account = await requireAdmin();
  const users = await loadUsers();
  return (
    <main className="fill">
      <h1>Gerenciamento de Usuários</h1>
      {users === null ? (
        <p className="state-message" role="alert">
          Não foi possível carregar os usuários.
        </p>
      ) : users.length === 0 ? (
        <p className="state-message">Nenhum usuário cadastrado.</p>
      ) : (
        <section className="scroll" aria-label="Usuários cadastrados" tabIndex={0}>
          <ul className="list">
            {users.map((user) => {
              const own = user.id === account.id;
              return (
                <li className={own ? "card highlight" : "card"} key={user.id}>
                  <h2>
                    {user.nome}
                    {own && " (você)"}
                  </h2>
                  <p>{user.email}</p>
                  <p>
                    #{user.id} ·{" "}
                    {user.papel === "administrador" ? "Administrador" : "Usuário"} ·{" "}
                    {user.restrita ? "Conta restrita" : "Conta ativa"}
                  </p>
                  {own ? (
                    <Link href="/conta">Gerenciar minha conta</Link>
                  ) : (
                    <UserActions user={user} />
                  )}
                </li>
              );
            })}
          </ul>
        </section>
      )}
    </main>
  );
}
