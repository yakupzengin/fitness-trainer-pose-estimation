import { useEffect, useState } from "react";
import { apiGet } from "../api/client";

type Summary = { finished_workouts: number; total_valid_reps: number };

export function Home({ onGoLibrary }: { onGoLibrary: () => void }) {
  const [summary, setSummary] = useState<Summary | null>(null);

  useEffect(() => {
    apiGet<Summary>("/api/v1/me/summary")
      .then(setSummary)
      .catch(() => setSummary({ finished_workouts: 0, total_valid_reps: 0 }));
  }, []);

  return (
    <section>
      <h1>Hoş geldin</h1>
      <p className="hint">
        Giriş yok: tarayıcı çereziyle misafir profilin. Veriler yalnızca bu cihazda kalır.
      </p>
      <div className="stat-row">
        <div className="card">
          <span>Tamamlanan antrenman</span>
          <strong>{summary?.finished_workouts ?? "—"}</strong>
        </div>
        <div className="card">
          <span>Toplam geçerli tekrar</span>
          <strong>{summary?.total_valid_reps ?? "—"}</strong>
        </div>
      </div>
      <button type="button" className="primary" onClick={onGoLibrary}>
        Egzersiz seç ve antrenmana başla
      </button>
    </section>
  );
}