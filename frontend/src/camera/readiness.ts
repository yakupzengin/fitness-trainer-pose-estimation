import type { CameraReadiness } from "./types";

/** Deterministic stub until getUserMedia + worker land (V-02). */
export function initialReadiness(): CameraReadiness {
  return {
    permission: "prompt",
    issues: ["no_device"],
    ready: false,
  };
}