import { useEffect, useState } from "react";
import { apiGet } from "../api/client";

type HistoryItem = {
  id: string;
  exercise_id: string;
  status: string;
  valid_reps: number;
  finished_at: string | null;
};

export function History() {
  const [items, setItems] = useState<HistoryItem[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    apiGet<{ items: HistoryItem[] }>("/api/v1/history")
      .then((data) => setItems(data.items ?? []))
      .catch((e) => setError(e instanceof Error ? e.message : "Geçmiş yüklenemedi"));
  }, []);

  if (error) {
    return <p className="error">{error}</p>;
  }

  if (items.length === 0) {
    return <p className="hint">Henüz bitmiş antrenman yok.</p>;
  }

  return (
    <ul className="grid">
      {items.map((item) => (
        <li key={item.id} className="card">
          <strong>{item.exercise_id}</strong>
          <span>{item.status}</span>
          <span>tekrar: {item.valid_reps}</span>
          <code>{item.finished_at ?? "—"}</code>
        </li>
      ))}
    </ul>
  );
}