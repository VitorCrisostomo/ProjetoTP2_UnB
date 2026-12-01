"use client";

import { useOptimistic, useState, useTransition } from "react";
import type { PreferenceRegion } from "@/lib/types";
import { setNotificationPreference } from "../actions";

function PreferenceSwitch({
  regionId,
  type,
}: {
  regionId: number;
  type: PreferenceRegion["tipos"][number];
}) {
  const [enabled, setEnabled] = useOptimistic(type.habilitado);
  const [pending, startTransition] = useTransition();
  const [error, setError] = useState("");
  return (
    <li>
      <label className="switch">
        {type.nome}
        <input
          type="checkbox"
          role="switch"
          checked={enabled}
          disabled={pending}
          onChange={({ target: { checked } }) =>
            startTransition(async () => {
              setError("");
              setEnabled(checked);
              const result = await setNotificationPreference(
                regionId,
                type.id,
                checked,
              ).catch(() => ({ error: "Não foi possível salvar a preferência." }));
              setError(result.error ?? "");
            })
          }
        />
      </label>
      {!pending && error && <p role="alert">{error}</p>}
    </li>
  );
}

/** Interruptores de aviso por tipo em cada região (HU10). */
export function NotificationPreferences({
  regions,
}: {
  regions: PreferenceRegion[] | null;
}) {
  return (
    <section aria-labelledby="preferences-title">
      <h2 id="preferences-title">Gerenciamento de Notificações</h2>
      {regions === null ? (
        <p className="state-message" role="alert">
          Não foi possível carregar as preferências de notificação.
        </p>
      ) : regions.length === 0 ? (
        <p className="state-message">Nenhuma região cadastrada.</p>
      ) : (
        <ul className="list scroll" aria-label="Preferências por região" tabIndex={0}>
          {regions.map((region) => (
            <li key={region.id}>
              <fieldset className="card">
                <legend>{region.nome}</legend>
                {region.tipos.length === 0 ? (
                  <p>Nenhum tipo de ocorrência nesta região.</p>
                ) : (
                  <ul className="list">
                    {region.tipos.map((type) => (
                      <PreferenceSwitch
                        key={type.id}
                        regionId={region.id}
                        type={type}
                      />
                    ))}
                  </ul>
                )}
              </fieldset>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
