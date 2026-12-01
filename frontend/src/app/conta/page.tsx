import { redirect } from "next/navigation";
import { AccountActions } from "@/features/conta/components/account-actions";
import { NotificationPreferences } from "@/features/conta/components/notification-preferences";
import { loadNotificationPreferences, readSession } from "@/features/conta/data";
import { OccurrenceList } from "@/features/ocorrencias/components/occurrence-list";
import { loadOccurrences, loadTypes } from "@/features/ocorrencias/data";

export default async function AccountPage() {
  const account = await readSession();
  if (!account) redirect("/login");
  const [occurrences, types, preferences] = await Promise.all([
    loadOccurrences(),
    loadTypes(),
    loadNotificationPreferences(),
  ]);
  return (
    <main>
      <h1>Gerenciar conta</h1>
      <dl className="card account-data">
        <dt>Nome</dt>
        <dd>{account.nome}</dd>
        <dt>E-mail</dt>
        <dd>{account.email}</dd>
        <dt>Perfil</dt>
        <dd>{account.papel}</dd>
      </dl>
      <AccountActions account={account} />
      <NotificationPreferences regions={preferences} />
      <section aria-labelledby="mine-title">
        <h2 id="mine-title">Minhas ocorrências</h2>
        <OccurrenceList
          mine
          types={types}
          occurrences={occurrences?.filter((o) => o.autor_id === account.id) ?? null}
        />
      </section>
    </main>
  );
}
