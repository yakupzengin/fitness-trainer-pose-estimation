import { useCallback, useEffect, useState } from "react";
import type { CameraPermissionState } from "./types";

export function useCameraPermission() {
  const [permission, setPermission] = useState<CameraPermissionState>("prompt");

  const request = useCallback(async () => {
    if (!navigator.mediaDevices?.getUserMedia) {
      setPermission("unavailable");
      return false;
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: "user", width: { ideal: 640 }, height: { ideal: 480 } },
        audio: false,
      });
      stream.getTracks().forEach((t) => t.stop());
      setPermission("granted");
      return true;
    } catch {
      setPermission("denied");
      return false;
    }
  }, []);

  useEffect(() => {
    if (typeof navigator === "undefined" || !navigator.permissions?.query) {
      return;
    }
    navigator.permissions
      .query({ name: "camera" as PermissionName })
      .then((status) => {
        setPermission(status.state === "granted" ? "granted" : "prompt");
      })
      .catch(() => undefined);
  }, []);

  return { permission, request };
}