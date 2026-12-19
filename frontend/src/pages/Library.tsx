import { useMemo, useState } from "react";
import type { ExerciseItem } from "./types";

type Props = {
  exercises: ExerciseItem[];
  onTrain: (id: string, displayName: string) => void;
};

export function Library({ exercises, onTrain }: Props) {
  const [query, setQuery] = useState("");
  const [mode, setMode] = useState<"" | "repetition" | "hold">("");

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return exercises.filter((ex) => {
      if (mode && ex.mode !== mode) return false;
      if (!q) return true;
      return ex.display_name.toLowerCase().includes(q) || ex.id.includes(q);
    });
  }, [exercises, query, mode]);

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
      </div>
      <ul className="grid">
        {filtered.map((ex) => (
          <li key={ex.id}>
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