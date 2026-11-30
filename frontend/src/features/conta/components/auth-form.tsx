"use client";

import Link from "next/link";
import { useActionState } from "react";
import { login, register } from "../auth-actions";

export function AuthForm({ mode }: { mode: "login" | "register" | "moderation" }) {
  const registering = mode === "register";
  const moderation = mode === "moderation";
  const [state, submit, pending] = useActionState(registering ? register : login, {});

  return (
    <main className="auth-page">
      <section className="auth-card" aria-labelledby="auth-title">
        <h1 id="auth-title">
          {registering ? "Criar conta" : moderation ? "Acesso à moderação" : "Entrar"}
        </h1>
        <form className="auth-form" action={submit}>
          {moderation && <input type="hidden" name="moderacao" value="true" />}
          {registering && (
            <label>
              Nome
              <input name="nome" autoComplete="name" required />
            </label>
          )}
          <label>
            E-mail
            <input type="email" name="email" autoComplete="email" required />
          </label>
          <label>
            Senha
            <input
              type="password"
              name="senha"
              autoComplete={registering ? "new-password" : "current-password"}
              minLength={registering ? 8 : undefined}
              aria-describedby={registering ? "password-hint" : undefined}
              required
            />
          </label>
          {registering && (
            <small id="password-hint">
              Use pelo menos 8 caracteres, com uma letra e um número.
            </small>
          )}
          {state.error && <p role="alert">{state.error}</p>}
          <button type="submit" disabled={pending}>
            {pending ? "Aguarde…" : registering ? "Criar conta" : "Entrar"}
          </button>
        </form>
        <div className="auth-links">
          {registering || moderation ? (
            <Link href="/login">Voltar ao login</Link>
          ) : (
            <>
              <Link href="/cadastro">Criar conta</Link>
              <Link href="/login?moderacao=1" className="auth-moderation">
                Entrar como moderador
              </Link>
            </>
          )}
        </div>
      </section>
    </main>
  );
}
