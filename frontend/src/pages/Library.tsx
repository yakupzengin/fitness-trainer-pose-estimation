import { useEffect, useMemo, useState } from "react";
import { apiDelete, apiGet, apiPut } from "../api/client";
import type { ExerciseItem } from "./types";

type Props = {
  exercises: ExerciseItem[];
  onTrain: (id: string, displayName: string) => void;
};

export function Library({ exercises, onTrain }: Props) {
  const [query, setQuery] = useState("");
  const [mode, setMode] = useState<"" | "repetition" | "hold">("");
  const [favoritesOnly, setFavoritesOnly] = useState(false);
  const [favorites, setFavorites] = useState<Set<string>>(new Set());

  useEffect(() => {
    void apiGet("/api/v1/me")
      .then(() => apiGet<{ items: string[] }>("/api/v1/me/favorites"))
      .then((data) => setFavorites(new Set(data.items)))
      .catch(() => setFavorites(new Set()));
  }, []);

  async function toggleFavorite(exerciseId: string) {
    const next = new Set(favorites);
    if (next.has(exerciseId)) {
      await apiDelete(`/api/v1/me/favorites/${exerciseId}`);
      next.delete(exerciseId);
    } else {
      await apiPut(`/api/v1/me/favorites/${exerciseId}`);
      next.add(exerciseId);
    }
    setFavorites(next);
  }

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return exercises.filter((ex) => {
      if (favoritesOnly && !favorites.has(ex.id)) return false;
      if (mode && ex.mode !== mode) return false;
      if (!q) return true;
      return ex.display_name.toLowerCase().includes(q) || ex.id.includes(q);
    });
  }, [exercises, query, mode, favoritesOnly, favorites]);

  return (
    <section>
      <h2>Kütüphane ({filtered.length})</h2>
      <div className="filters">
        <input
          type="search"
          placeholder="Ara…"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          aria-label="Egzersiz ara"
        />
        <select value={mode} onChange={(e) => setMode(e.target.value as typeof mode)}>
          <option value="">Tüm modlar</option>
          <option value="repetition">Tekrar</option>
          <option value="hold">Hold</option>
        </select>
        <label className="check">
          <input
            type="checkbox"
            checked={favoritesOnly}
            onChange={(e) => setFavoritesOnly(e.target.checked)}
          />
          Favoriler
        </label>
      </div>
      <ul className="grid">
        {filtered.map((ex) => (
          <li key={ex.id} className="card-li">
            <button
              type="button"
              className="fav"
              aria-label={favorites.has(ex.id) ? "Favoriden çıkar" : "Favoriye ekle"}
              onClick={() => void toggleFavorite(ex.id).catch(console.error)}
            >
              {favorites.has(ex.id) ? "★" : "☆"}
            </button>
            <button
              type="button"
              className="card card-btn"
              onClick={() => onTrain(ex.id, ex.display_name)}
            >
              <strong>{ex.display_name}</strong>
              <span>{ex.mode}</span>
              <code>{ex.id}</code>
            </button>
          </li>
        ))}
      </ul>
    </section>
  );
}