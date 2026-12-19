import { useEffect, useState } from "react";
import { apiGet } from "../api/client";
import type { MeProfile } from "./types";

export function Profile() {
  const [profile, setProfile] = useState<MeProfile | null>(null);
  const [error, setError] = useState<string | null>(null);

  const [favorites, setFavorites] = useState<string[]>([]);

  useEffect(() => {
    void apiGet<MeProfile>("/api/v1/me")
      .then(setProfile)
      .catch((e) => setError(e instanceof Error ? e.message : "Profil yüklenemedi"));
    void apiGet<{ items: string[] }>("/api/v1/me/favorites")
      .then((f) => setFavorites(f.items))
      .catch(() => setFavorites([]));
  }, []);

  if (error) return <p className="error">{error}</p>;
  if (!profile) return <p className="hint">Yükleniyor…</p>;

  const prefs = profile.preferences;
  return (
    <section>
      <h2>Profil</h2>
      <dl className="kv">
        <dt>Görünen ad</dt>
        <dd>{prefs.display_name ?? "—"}</dd>
        <dt>Misafir ref</dt>
        <dd>
          <code>{profile.guest_ref}</code>
        </dd>
        <dt>Dil</dt>
        <dd>{prefs.locale}</dd>
        <dt>Tema</dt>
        <dd>{prefs.theme}</dd>
        <dt>Birim</dt>
        <dd>{prefs.units}</dd>
      </dl>
      <h3>Favori egzersizler</h3>
      {favorites.length === 0 ? (
        <p className="hint">Kütüphanede ☆ ile favori ekleyebilirsin.</p>
      ) : (
        <ul>
          {favorites.map((id) => (
            <li key={id}>
              <code>{id}</code>
            </li>
          ))}
        </ul>
      )}
      <p className="hint">Tam hesap yok; ayarlardan adını güncelleyebilirsin.</p>
    </section>
  );
}