import { useCallback, useState } from "react";
import { apiGet, apiPost } from "../api/client";
import { SYNTHETIC_SQUAT_FRAMES } from "../camera/syntheticSquat";
import { useCameraPermission } from "../camera/useCameraPermission";

type Props = {
  exerciseId: string;
  displayName: string;
  onBack: () => void;
};

type Workout = {
  id: string;
  status: string;
  valid_reps: number;
  score?: { value: number | null; confidence: number | null };
};

export function Train({ exerciseId, displayName, onBack }: Props) {
  const { permission, request: requestCamera } = useCameraPermission();
  const [workoutId, setWorkoutId] = useState<string | null>(null);
  const [validReps, setValidReps] = useState(0);
  const [status, setStatus] = useState<string>("idle");
  const [message, setMessage] = useState<string | null>(null);
  const [score, setScore] = useState<number | null>(null);

  const begin = useCallback(async () => {
    setMessage(null);
    try {
      const created = await apiPost<{ id: string }>("/api/v1/workouts", {
        exercise_id: exerciseId,
        target_reps: 8,
        target_sets: 3,
      });
      setWorkoutId(created.id);
      await apiPost(`/api/v1/workouts/${created.id}/actions`, { action: "start" });
      setStatus("active");
    } catch (e) {
      setMessage(e instanceof Error ? e.message : "Workout başlatılamadı");
    }
  }, [exerciseId]);

  const runSyntheticRep = useCallback(async () => {
    if (!workoutId) return;
    if (exerciseId !== "squat") {
      setMessage("Sentetik demo şimdilik yalnızca squat için.");
      return;
    }
    setMessage("Sentetik squat akışı oynatılıyor…");
    try {
      for (let seq = 0; seq < SYNTHETIC_SQUAT_FRAMES.length; seq++) {
        const frame = SYNTHETIC_SQUAT_FRAMES[seq];
        const res = await apiPost<{ valid_reps: number }>(
          `/api/v1/workouts/${workoutId}/landmarks`,
          {
            t_us: frame.t_us,
            sequence: seq,
            landmarks: frame.landmarks,
          },
        );
        setValidReps(res.valid_reps);
      }
      setMessage("Rep tamamlandı (sentetik).");
    } catch (e) {
      setMessage(e instanceof Error ? e.message : "Örnek gönderilemedi");
    }
  }, [workoutId, exerciseId]);

  const finish = useCallback(async () => {
    if (!workoutId) return;
    try {
      const res = await apiPost<Workout>(`/api/v1/workouts/${workoutId}/actions`, {
        action: "finish",
      });
      setStatus(res.status);
      setValidReps(res.valid_reps);
      const full = await apiGet<Workout>(`/api/v1/workouts/${workoutId}`);
      setScore(full.score?.value ?? null);
    } catch (e) {
      setMessage(e instanceof Error ? e.message : "Bitirilemedi");
    }
  }, [workoutId]);

  return (
    <section className="train">
      <button type="button" className="link" onClick={onBack}>
        ← Kütüphaneye dön
      </button>
      <h2>{displayName}</h2>
      <p className="meta">
        Kamera: <code>{permission}</code> · durum: <code>{status}</code>
      </p>
      <div className="train-actions">
        {!workoutId && (
          <button type="button" onClick={begin}>
            Antrenmana başla
          </button>
        )}
        {workoutId && status === "active" && (
          <>
            <button type="button" onClick={() => requestCamera()}>
              Kamera izni dene
            </button>
            <button type="button" onClick={runSyntheticRep}>
              Sentetik 1 rep (demo)
            </button>
            <button type="button" onClick={finish}>
              Bitir
            </button>
          </>
        )}
      </div>
      <p className="counter">
        Geçerli tekrar: <strong>{validReps}</strong>
      </p>
      {score !== null && (
        <p className="score">
          Oturum skoru: <strong>{score}</strong> (0–1, tıbbi değerlendirme değildir)
        </p>
      )}
      {message && <p className="hint">{message}</p>}
    </section>
  );
}