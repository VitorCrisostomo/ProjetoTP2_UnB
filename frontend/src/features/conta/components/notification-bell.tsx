"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import type { Notice } from "@/lib/types";
import { clearNotifications, loadNotifications } from "../actions";

const seenKey = (accountId: number) => `tp2:avisos-vistos:${accountId}`;

function readSeen(accountId: number) {
  try {
    return Number(localStorage.getItem(seenKey(accountId))) || 0;
  } catch {
    return 0;
  }
}

/**
 * Sino do cabeçalho com a caixa de avisos da conta. Atualiza a cada 30 s e ao
 * focar a janela; o último aviso visto fica no `localStorage` por conta.
 */
export function NotificationBell({ accountId }: { accountId: number }) {
  const [items, setItems] = useState<Notice[] | null>(null);
  const [error, setError] = useState("");
  const [open, setOpen] = useState(false);
  const [seen, setSeen] = useState(0);
  const [clearing, setClearing] = useState(false);
  const root = useRef<HTMLDivElement>(null);
  const latest = items?.[0]?.id ?? 0;
  const unread = !open && latest > seen;

  const refresh = useCallback(async () => {
    const list = await loadNotifications().catch(() => null);
    setError(list ? "" : "Não foi possível atualizar as notificações.");
    if (list) setItems(list);
  }, []);

  useEffect(() => {
    const update = () => void refresh();
    const initial = window.setTimeout(() => {
      setSeen(readSeen(accountId));
      update();
    }, 0);
    const timer = window.setInterval(() => {
      if (!document.hidden) update();
    }, 30_000);
    window.addEventListener("focus", update);
    return () => {
      clearTimeout(initial);
      clearInterval(timer);
      window.removeEventListener("focus", update);
    };
  }, [accountId, refresh]);

  const toggle = useCallback(() => {
    setOpen(!open);
    setSeen(latest);
    try {
      localStorage.setItem(seenKey(accountId), String(latest));
    } catch {
      // Sem armazenamento, a leitura vale só nesta página.
    }
    if (!open) void refresh();
  }, [open, latest, accountId, refresh]);

  useEffect(() => {
    if (!open) return;
    const outside = (event: PointerEvent) => {
      if (!root.current?.contains(event.target as Node)) toggle();
    };
    const escape = (event: KeyboardEvent) => {
      if (event.key !== "Escape") return;
      toggle();
      root.current?.querySelector("button")?.focus();
    };
    document.addEventListener("pointerdown", outside);
    document.addEventListener("keydown", escape);
    return () => {
      document.removeEventListener("pointerdown", outside);
      document.removeEventListener("keydown", escape);
    };
  }, [open, toggle]);

  async function clear() {
    setClearing(true);
    const cleared = await clearNotifications(latest).then(
      (result) => !result.error,
      () => false,
    );
    setError(cleared ? "" : "Não foi possível limpar as notificações.");
    if (cleared) setItems([]);
    setClearing(false);
  }

  return (
    <div ref={root} className="notification-bell">
      <button
        type="button"
        className={unread ? "unread" : undefined}
        aria-label={unread ? "Novas notificações" : "Notificações"}
        aria-expanded={open}
        aria-controls={open ? "account-inbox" : undefined}
        onClick={toggle}
      >
        <svg
          aria-hidden="true"
          width="22"
          height="22"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          strokeWidth="1.7"
          strokeLinecap="round"
          strokeLinejoin="round"
        >
          <path d="M18 8a6 6 0 0 0-12 0c0 6-2 7-3 9h18c-1-2-3-3-3-9ZM10 20a2.3 2.3 0 0 0 4 0" />
        </svg>
      </button>
      {open && (
        <section id="account-inbox" aria-label="Notificações">
          <h2>Notificações</h2>
          <button
            type="button"
            disabled={!latest || clearing}
            onClick={() => void clear()}
          >
            {clearing ? "Limpando…" : "Limpar notificações"}
          </button>
          {error && <p role="alert">{error}</p>}
          {items?.length ? (
            <ul className="list scroll" aria-label="Avisos" tabIndex={0}>
              {items.map((item) => (
                <li className="card" key={item.id}>
                  {item.mensagem}
                </li>
              ))}
            </ul>
          ) : (
            !error && (
              <p>{items ? "Nenhuma notificação." : "Carregando notificações…"}</p>
            )
          )}
        </section>
      )}
    </div>
  );
}
