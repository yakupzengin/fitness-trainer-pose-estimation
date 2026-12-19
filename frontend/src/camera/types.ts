/** V-02 camera worker contracts (scaffold). */

export type CameraPermissionState = "prompt" | "granted" | "denied" | "unavailable";

export type ReadinessIssue =
  | "no_device"
  | "track_ended"
  | "worker_init_failed"
  | "low_confidence";

export type CameraReadiness = {
  permission: CameraPermissionState;
  issues: ReadinessIssue[];
  ready: boolean;
};