import { AccountActions } from "@/features/conta/components/account-actions";
import { NotificationPreferences } from "@/features/conta/components/notification-preferences";
import { redirect } from "next/navigation";
import { PageTabs } from "@/components/page-tabs";
import { loadNotificationPreferences, readSession } from "@/features/conta/data";
import { loadOccurrences } from "@/features/ocorrencias/load-occurrences";
import { loadTypes } from "@/features/ocorrencias/create-occurrence";
import { OccurrenceList } from "@/features/ocorrencias/components/occurrence-list";

export default async function AccountPage() {
  const account = await readSession();
  if (!account) redirect("/login");
  const [all, types, preferences] = await Promise.all([
    loadOccurrences(),
    loadTypes(),
    loadNotificationPreferences(),
  ]);
  return (
    <main>
      <h1>Gerenciar conta</h1>
      <PageTabs active="/conta" admin={account.papel === "administrador"} />
      <dl className="account-data">
        <dt>Nome</dt>
        <dd>{account.nome}</dd>
        <dt>E-mail</dt>
        <dd>{account.email}</dd>
        <dt>Perfil</dt>
        <dd>{account.papel}</dd>
      </dl>
      <AccountActions account={account} />
      <NotificationPreferences regions={preferences} />
      <OccurrenceList
        managed
        catalog={types}
        occurrences={all?.filter((o) => o.autor_id === account.id) ?? null}
      />
    </main>
  );
}
