import { useEffect, useState } from "react";
import { apiGet } from "./api/client";
import { History } from "./pages/History";
import { Train } from "./pages/Train";

type ExerciseItem = { id: string; display_name: string; mode: string };

type View =
  | { kind: "library" }
  | { kind: "train"; exerciseId: string; displayName: string };

export function App() {
  const [exercises, setExercises] = useState<ExerciseItem[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [view, setView] = useState<View>({ kind: "library" });

  useEffect(() => {
    apiGet<{ items: ExerciseItem[] }>("/api/v1/exercises")
      .then((data) => setExercises(data.items ?? []))
      .catch(() => setError("API bağlantısı kurulamadı. `coach serve` çalışıyor olmalı."));
  }, []);

  if (view.kind === "train") {
    return (
      <main className="shell">
        <Train
          exerciseId={view.exerciseId}
          displayName={view.displayName}
          onBack={() => setView({ kind: "library" })}
        />
      </main>
    );
  }

  return (
    <main className="shell">
      <header>
        <h1>Kinetiq Coach</h1>
        <p className="tagline">Hareket odaklı koçluk · v2 katalog</p>
      </header>
      {error && <p className="error">{error}</p>}
      <section>
        <h2>Geçmiş</h2>
        <History />
      </section>
      <section>
        <h2>Egzersizler ({exercises.length})</h2>
        <ul className="grid">
          {exercises.map((ex) => (
            <li key={ex.id}>
              <button
                type="button"
                className="card card-btn"
                onClick={() =>
                  setView({ kind: "train", exerciseId: ex.id, displayName: ex.display_name })
                }
              >
                <strong>{ex.display_name}</strong>
                <span>{ex.mode}</span>
                <code>{ex.id}</code>
              </button>
            </li>
          ))}
        </ul>
      </section>
    </main>
  );
}