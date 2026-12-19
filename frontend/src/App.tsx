import { useEffect, useState } from "react";

type ExerciseItem = { id: string; display_name: string; mode: string };

export function App() {
  const [exercises, setExercises] = useState<ExerciseItem[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch("/api/v1/exercises")
      .then((r) => r.json())
      .then((data) => setExercises(data.items ?? []))
      .catch(() => setError("API bağlantısı kurulamadı. `coach serve` çalışıyor olmalı."));
  }, []);

  return (
    <main className="shell">
      <header>
        <h1>Kinetiq Coach</h1>
        <p className="tagline">Hareket odaklı koçluk · v2 katalog</p>
      </header>
      {error && <p className="error">{error}</p>}
      <section>
        <h2>Egzersizler ({exercises.length})</h2>
        <ul className="grid">
          {exercises.map((ex) => (
            <li key={ex.id} className="card">
              <strong>{ex.display_name}</strong>
              <span>{ex.mode}</span>
              <code>{ex.id}</code>
            </li>
          ))}
        </ul>
      </section>
    </main>
  );
}