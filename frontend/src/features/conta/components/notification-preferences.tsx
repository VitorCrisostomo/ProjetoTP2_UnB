"use client";

import { useOptimistic, useState, useTransition } from "react";
import {
  setNotificationPreference,
  type PreferenceRegion,
  type RegionalType,
} from "../notification-preferences";

function PreferenceSwitch({
  regionId,
  type,
}: {
  regionId: number;
  type: RegionalType;
}) {
  const [enabled, setEnabled] = useOptimistic(type.habilitado);
  const [pending, startTransition] = useTransition();
  const [error, setError] = useState<string | null>(null);
  return (
    <li>
      <label className="preference-switch">
        {type.nome}
        <input
          type="checkbox"
          role="switch"
          checked={enabled}
          disabled={pending}
          onChange={(event) => {
            const checked = event.target.checked;
            setError(null);
            startTransition(async () => {
              setEnabled(checked);
              try {
                setError(await setNotificationPreference(regionId, type.id, checked));
              } catch {
                setError("Não foi possível salvar a preferência. Tente novamente.");
              }
            });
          }}
        />
      </label>
      {!pending && error && <p role="alert">{error}</p>}
    </li>
  );
}

export function NotificationPreferences({
  regions,
}: {
  regions: PreferenceRegion[] | null;
}) {
  return (
    <section aria-labelledby="notification-preferences-title">
      <h2 id="notification-preferences-title">Gerenciamento de Notificações</h2>
      {regions === null ? (
        <p className="state-message" role="alert">
          Não foi possível carregar as preferências de notificação.
        </p>
      ) : regions.length === 0 ? (
        <p className="state-message">Nenhuma região cadastrada.</p>
      ) : (
        <div
          className="occurrence-results type-results"
          role="region"
          aria-label="Preferências por região"
          tabIndex={0}
        >
          <ul className="occurrence-list">
            {regions.map((region) => (
              <li key={region.id}>
                <fieldset className="occurrence-card preference-region">
                  <legend>{region.nome}</legend>
                  {region.tipos.length === 0 ? (
                    <p>Nenhum tipo de ocorrência nesta região.</p>
                  ) : (
                    <ul className="occurrence-list">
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
        </div>
      )}
    </section>
  );
}
