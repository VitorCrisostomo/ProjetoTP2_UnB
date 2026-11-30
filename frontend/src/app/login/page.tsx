import { redirect } from "next/navigation";
import { AuthForm } from "@/features/conta/components/auth-form";
import { readSession } from "@/features/conta/session";

export default async function LoginPage({
  searchParams,
}: {
  searchParams: Promise<{ moderacao?: string | string[] }>;
}) {
  if (await readSession()) redirect("/mapa");
  const { moderacao } = await searchParams;
  return (
    <AuthForm
      key={moderacao === "1" ? "moderation" : "login"}
      mode={moderacao === "1" ? "moderation" : "login"}
    />
  );
}
