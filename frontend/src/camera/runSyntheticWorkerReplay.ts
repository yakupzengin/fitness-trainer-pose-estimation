import { SYNTHETIC_SQUAT_FRAMES } from "./syntheticSquat";
import { createPoseWorker } from "./poseWorker";

const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));

export async function runSyntheticWorkerReplay(
  onLandmarks: (
    sequence: number,
    t_us: number,
    landmarks: Record<string, [number, number]>,
  ) => Promise<void>,
): Promise<void> {
  const worker = createPoseWorker();

  for (let seq = 0; seq < SYNTHETIC_SQUAT_FRAMES.length; seq++) {
    const frame = SYNTHETIC_SQUAT_FRAMES[seq];
    if (worker) {
      await new Promise<void>((resolve, reject) => {
        const onMessage = (ev: MessageEvent) => {
          const msg = ev.data;
          if (msg?.type !== "landmarks") return;
          worker.removeEventListener("message", onMessage);
          void onLandmarks(msg.sequence, msg.t_us, msg.landmarks).then(resolve).catch(reject);
        };
        worker.addEventListener("message", onMessage);
        worker.postMessage({
          type: "tick",
          sequence: seq,
          t_us: frame.t_us,
          landmarks: frame.landmarks,
        });
      });
    } else {
      await onLandmarks(seq, frame.t_us, frame.landmarks);
    }
    await sleep(60);
  }

  worker?.terminate();
}