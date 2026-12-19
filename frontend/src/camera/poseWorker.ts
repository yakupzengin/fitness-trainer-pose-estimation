/**
 * Pose worker scaffold (V-02). Future: Tasks WASM inference; no raw frame upload.
 */
export type WorkerOutMessage =
  | { type: "ready" }
  | { type: "landmarks"; sequence: number; t_us: number; landmarks: Record<string, [number, number]> };

export function createPoseWorker(): Worker | null {
  if (typeof Worker === "undefined") {
    return null;
  }
  const blob = new Blob(
    [
      `self.onmessage = (ev) => {
        const msg = ev.data;
        if (msg?.type !== "tick") return;
        self.postMessage({ type: "landmarks", sequence: msg.sequence, t_us: msg.t_us, landmarks: msg.landmarks });
      };`,
    ],
    { type: "application/javascript" },
  );
  return new Worker(URL.createObjectURL(blob));
}