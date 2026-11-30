"use client";
import { useState, useRef, useEffect, useCallback } from "react";
import { clearInbox, loadInbox, type InboxItem } from "../load-inbox";

export function NotificationBell({ accountId }: { accountId: number }) {
  const [items, setItems] = useState<InboxItem[] | null>(null);
  const [clearing, setClearing] = useState(false);
  const [clearFailed, setClearFailed] = useState(false);
  const clearedThrough = useRef(0);
  const [failed, setFailed] = useState(false);
  const [unread, setUnread] = useState(false);
  const [open, setOpen] = useState(false);
  const expanded = useRef(false);
  const root = useRef<HTMLDivElement>(null);
  const request = useRef(0);
  const seen = useRef(0);
  const storageKey = `tp2:avisos-vistos:${accountId}`;
  const markSeen = useCallback(
    (list: InboxItem[]) => {
      seen.current = Math.max(seen.current, list[0]?.id ?? 0);
      try {
        localStorage.setItem(storageKey, String(seen.current));
      } catch {
        /* Mantém a leitura nesta sessão. */
      }
      setUnread(false);
    },
    [storageKey],
  );
  const refresh = useCallback(async () => {
    const sequence = ++request.current;
    const result = await loadInbox(accountId).catch(() => null);
    if (sequence !== request.current) return;
    const list = result?.filter((item) => item.id > clearedThrough.current) ?? null;
    setFailed(list === null);
    if (!list) return;
    try {
      seen.current = Math.max(
        seen.current,
        Number(localStorage.getItem(storageKey)) || 0,
      );
    } catch {
      /* Armazenamento indisponível. */
    }
    setItems(list);
    if (expanded.current) markSeen(list);
    else setUnread(list.some((item) => item.id > seen.current));
  }, [accountId, storageKey, markSeen]);
  useEffect(() => {
    const update = () => {
      void refresh();
    };
    const initial = window.setTimeout(update, 0);
    const timer = window.setInterval(() => {
      if (!document.hidden) void refresh();
    }, 30000);
    window.addEventListener("focus", update);
    return () => {
      clearTimeout(initial);
      clearInterval(timer);
      window.removeEventListener("focus", update);
    };
  }, [refresh]);
  useEffect(() => {
    if (!open) return;
    function close() {
      expanded.current = false;
      setOpen(false);
    }
    function outside(event: PointerEvent) {
      if (!root.current?.contains(event.target as Node)) close();
    }
    function escape(event: KeyboardEvent) {
      if (event.key === "Escape") {
        close();
        root.current?.querySelector("button")?.focus();
      }
    }
    document.addEventListener("pointerdown", outside);
    document.addEventListener("keydown", escape);
    return () => {
      document.removeEventListener("pointerdown", outside);
      document.removeEventListener("keydown", escape);
    };
  }, [open]);
  async function clearDisplayed() {
    if (!items?.length || clearing) return;
    const lastId = items[0].id;
    setClearing(true);
    setClearFailed(false);
    if (await clearInbox(accountId, lastId).catch(() => false)) {
      clearedThrough.current = lastId;
      setItems((current) => current?.filter((item) => item.id > lastId) ?? []);
    } else setClearFailed(true);
    setClearing(false);
  }
  return (
    <div ref={root} className="notification-bell">
      <button
        type="button"
        className={unread ? "has-unread" : undefined}
        aria-label={unread ? "Novas notificações" : "Notificações"}
        aria-expanded={open}
        aria-controls={open ? "account-inbox" : undefined}
        onClick={() => {
          expanded.current = !open;
          setOpen(!open);
          if (!open) {
            if (items) markSeen(items);
            void refresh();
          }
        }}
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
            disabled={!items?.length || clearing}
            onClick={() => void clearDisplayed()}
          >
            {clearing ? "Limpando…" : "Limpar notificações"}
          </button>
          {clearFailed && <p role="alert">Não foi possível limpar as notificações.</p>}
          {failed && <p role="alert">Não foi possível atualizar as notificações.</p>}
          {items?.length ? (
            <ul
              tabIndex={0}
              aria-label="Ocorrências de interesse"
              className="occurrence-list inbox-results"
            >
              {items.map((item) => (
                <li className="occurrence-card" key={item.id}>
                  {item.mensagem}
                </li>
              ))}
            </ul>
          ) : (
            !failed && (
              <p>{items ? "Nenhuma notificação." : "Carregando notificações…"}</p>
            )
          )}
        </section>
      )}
    </div>
  );
}
