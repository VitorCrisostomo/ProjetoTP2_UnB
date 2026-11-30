import { redirect } from "next/navigation";
import { AuthForm } from "@/features/conta/components/auth-form";
import { readSession } from "@/features/conta/session";

export default async function RegistrationPage() {
  if (await readSession()) redirect("/mapa");
  return <AuthForm mode="register" />;
}
