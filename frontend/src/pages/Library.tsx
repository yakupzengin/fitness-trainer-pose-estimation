import type { ExerciseItem } from "./types";

type Props = {
  exercises: ExerciseItem[];
  onTrain: (id: string, displayName: string) => void;
};

export function Library({ exercises, onTrain }: Props) {
  return (
    <section>
      <h2>Kütüphane ({exercises.length})</h2>
      <ul className="grid">
        {exercises.map((ex) => (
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