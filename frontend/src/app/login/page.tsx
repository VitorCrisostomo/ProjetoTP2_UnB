import { redirect } from "next/navigation";
import { AuthForm } from "@/features/conta/components/auth-form";
import { readSession } from "@/features/conta/data";

export default async function LoginPage() {
  if (await readSession()) redirect("/mapa");
  return <AuthForm mode="login" />;
}
