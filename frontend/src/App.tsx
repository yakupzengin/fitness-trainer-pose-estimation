import { useEffect, useState } from "react";
import { apiGet } from "./api/client";
import { History } from "./pages/History";
import { Home } from "./pages/Home";
import { Library } from "./pages/Library";
import { Profile } from "./pages/Profile";
import { Settings } from "./pages/Settings";
import { Train } from "./pages/Train";
import type { ExerciseItem } from "./pages/types";
import { AppShell, type NavId } from "./shell/AppShell";

type View =
  | { kind: "nav"; page: NavId }
  | { kind: "train"; exerciseId: string; displayName: string };

export function App() {
  const [exercises, setExercises] = useState<ExerciseItem[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [view, setView] = useState<View>({ kind: "nav", page: "home" });

  useEffect(() => {
    apiGet<{ items: ExerciseItem[] }>("/api/v1/exercises")
      .then((data) => setExercises(data.items ?? []))
      .catch(() => setError("API bağlantısı kurulamadı. `coach serve` çalışıyor olmalı."));
  }, []);

  if (view.kind === "train") {
    return (
      <AppShell active="library" onNavigate={(p) => setView({ kind: "nav", page: p })}>
        <Train
          exerciseId={view.exerciseId}
          displayName={view.displayName}
          onBack={() => setView({ kind: "nav", page: "library" })}
        />
      </AppShell>
    );
  }

  const page = view.page;

  return (
    <AppShell active={page} onNavigate={(p) => setView({ kind: "nav", page: p })}>
      {error && <p className="error">{error}</p>}
      {page === "home" && (
        <Home onGoLibrary={() => setView({ kind: "nav", page: "library" })} />
      )}
      {page === "library" && (
        <Library
          exercises={exercises}
          onTrain={(exerciseId, displayName) =>
            setView({ kind: "train", exerciseId, displayName })
          }
        />
      )}
      {page === "history" && (
        <section>
          <h2>Geçmiş</h2>
          <History />
        </section>
      )}
      {page === "profile" && <Profile />}
      {page === "settings" && <Settings />}
    </AppShell>
  );
}