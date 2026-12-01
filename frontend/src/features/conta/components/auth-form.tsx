"use client";

import Link from "next/link";
import { useActionState } from "react";
import { login, register } from "../actions";

/** Formulário de login (HU01) ou de cadastro (HU02). */
export function AuthForm({ mode }: { mode: "login" | "register" }) {
  const registering = mode === "register";
  const [state, submit, pending] = useActionState(registering ? register : login, {});

  return (
    <main className="auth-page">
      <section className="card" aria-labelledby="auth-title">
        <h1 id="auth-title">{registering ? "Criar conta" : "Entrar"}</h1>
        <form className="form" action={submit}>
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
          <button type="submit" className="primary" disabled={pending}>
            {pending ? "Aguarde…" : registering ? "Criar conta" : "Entrar"}
          </button>
        </form>
        <p>
          {registering ? (
            <Link href="/login">Voltar ao login</Link>
          ) : (
            <Link href="/cadastro">Criar conta</Link>
          )}
        </p>
      </section>
    </main>
  );
}
