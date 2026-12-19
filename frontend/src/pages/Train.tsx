import { useCallback, useEffect, useState } from "react";
import { apiGet, apiPost } from "../api/client";
import { CameraPreview } from "../camera/CameraPreview";
import { runSyntheticWorkerReplay } from "../camera/runSyntheticWorkerReplay";
import { useCameraPermission } from "../camera/useCameraPermission";

type Props = {
  exerciseId: string;
  displayName: string;
  onBack: () => void;
};

type WorkoutPayload = {
  id: string;
  status: string;
  valid_reps: number;
  reps_in_set: number;
  current_set: number;
  completed_sets: number;
  target_reps: number;
  score?: { value: number | null; confidence: number | null };
};

export function Train({ exerciseId, displayName, onBack }: Props) {
  const { permission, request: requestCamera } = useCameraPermission();
  const [cameraOn, setCameraOn] = useState(false);
  const [workoutId, setWorkoutId] = useState<string | null>(null);
  const [validReps, setValidReps] = useState(0);
  const [repsInSet, setRepsInSet] = useState(0);
  const [currentSet, setCurrentSet] = useState(1);
  const [status, setStatus] = useState<string>("idle");
  const [message, setMessage] = useState<string | null>(null);
  const [score, setScore] = useState<number | null>(null);
  const [cameraView, setCameraView] = useState<string | null>(null);
  const [countdown, setCountdown] = useState<number | null>(null);

  useEffect(() => {
    void apiGet<{ camera_view: string; features: string[] }>(`/api/v1/exercises/${exerciseId}`)
      .then((d) => setCameraView(d.camera_view))
      .catch(() => setCameraView(null));
  }, [exerciseId]);

  const applyWorkout = (w: WorkoutPayload) => {
    setStatus(w.status);
    setValidReps(w.valid_reps);
    setRepsInSet(w.reps_in_set);
    setCurrentSet(w.current_set);
  };

  const action = useCallback(
    async (name: string) => {
      if (!workoutId) return;
      const res = await apiPost<WorkoutPayload>(`/api/v1/workouts/${workoutId}/actions`, {
        action: name,
      });
      applyWorkout(res);
      if (name === "finish") {
        const full = await apiGet<WorkoutPayload>(`/api/v1/workouts/${workoutId}`);
        setScore(full.score?.value ?? null);
      }
    },
    [workoutId],
  );

  const begin = useCallback(async () => {
    setMessage(null);
    setScore(null);
    for (const n of [3, 2, 1]) {
      setCountdown(n);
      await new Promise((r) => setTimeout(r, 700));
    }
    setCountdown(null);
    try {
      const created = await apiPost<{ id: string }>("/api/v1/workouts", {
        exercise_id: exerciseId,
        target_reps: 8,
        target_sets: 3,
      });
      setWorkoutId(created.id);
      const started = await apiPost<WorkoutPayload>(
        `/api/v1/workouts/${created.id}/actions`,
        { action: "start" },
      );
      applyWorkout(started);
    } catch (e) {
      setMessage(e instanceof Error ? e.message : "Workout başlatılamadı");
    }
  }, [exerciseId]);

  const runSyntheticRep = useCallback(async () => {
    if (!workoutId || status !== "active") return;
    if (exerciseId !== "squat") {
      setMessage("Sentetik demo şimdilik yalnızca squat için.");
      return;
    }
    setMessage("Worker + sentetik squat akışı…");
    try {
      await runSyntheticWorkerReplay(async (seq, t_us, landmarks) => {
        const res = await apiPost<{ valid_reps: number }>(
          `/api/v1/workouts/${workoutId}/landmarks`,
          { t_us, sequence: seq, landmarks },
        );
        setValidReps(res.valid_reps);
      });
      const detail = await apiGet<WorkoutPayload>(`/api/v1/workouts/${workoutId}`);
      applyWorkout(detail);
      setMessage("Rep tamamlandı (sentetik).");
    } catch (e) {
      setMessage(e instanceof Error ? e.message : "Örnek gönderilemedi");
    }
  }, [workoutId, exerciseId, status]);

  const enableCamera = useCallback(async () => {
    const ok = await requestCamera();
    setCameraOn(ok);
  }, [requestCamera]);

  const isActive = status === "active";
  const isPaused = status === "paused";
  const isResting = status === "resting";
  const isFinished = status === "finished";

  return (
    <section className="train">
      <button type="button" className="link" onClick={onBack}>
        ← Kütüphaneye dön
      </button>
      <h2>{displayName}</h2>
      {countdown !== null && <p className="countdown">{countdown}</p>}
      {cameraView && (
        <p className="hint">
          Önerilen kamera: <code>{cameraView}</code>
        </p>
      )}
      <p className="meta">
        Kamera: <code>{permission}</code> · durum: <code>{status}</code> · set{" "}
        <strong>{currentSet}</strong> · set içi tekrar <strong>{repsInSet}</strong>
      </p>
      <CameraPreview enabled={cameraOn} />
      <div className="train-actions">
        {!workoutId && (
          <button type="button" onClick={begin}>
            Antrenmana başla
          </button>
        )}
        {workoutId && !isFinished && (
          <>
            <button type="button" onClick={enableCamera}>
              Kamera önizleme
            </button>
            {isActive && (
              <>
                <button type="button" onClick={runSyntheticRep}>
                  Sentetik 1 rep
                </button>
                <button
                  type="button"
                  onClick={() => void action("pause").catch((e) => setMessage(String(e)))}
                >
                  Duraklat
                </button>
                <button
                  type="button"
                  onClick={() => void action("end_set").catch((e) => setMessage(String(e)))}
                >
                  Seti bitir
                </button>
              </>
            )}
            {isPaused && (
              <button
                type="button"
                onClick={() => void action("resume").catch((e) => setMessage(String(e)))}
              >
                Devam
              </button>
            )}
            {isResting && (
              <button
                type="button"
                onClick={() => void action("begin_set").catch((e) => setMessage(String(e)))}
              >
                Sonraki set
              </button>
            )}
            <button
              type="button"
              onClick={() => void action("finish").catch((e) => setMessage(String(e)))}
            >
              Antrenmanı bitir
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