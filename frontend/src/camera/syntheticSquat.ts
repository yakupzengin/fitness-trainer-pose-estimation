/** Deterministic squat landmarks for dev/synthetic train (no camera frames). */

export type LandmarkMap = Record<string, [number, number]>;

const STRAIGHT: LandmarkMap = {
  left_hip: [0, 0.5],
  left_knee: [0, 0.8],
  left_ankle: [0, 1.0],
};

const BENT: LandmarkMap = {
  left_hip: [0, 0.5],
  left_knee: [0.35, 0.76],
  left_ankle: [0, 1.0],
};

/** One full squat rep timeline in microseconds. */
export const SYNTHETIC_SQUAT_FRAMES: { t_us: number; landmarks: LandmarkMap }[] = [
  { t_us: 0, landmarks: STRAIGHT },
  { t_us: 500_000, landmarks: BENT },
  { t_us: 1_000_000, landmarks: BENT },
  { t_us: 1_200_000, landmarks: BENT },
  { t_us: 1_700_000, landmarks: STRAIGHT },
  { t_us: 2_200_000, landmarks: STRAIGHT },
];