import { useEffect, useRef, useState } from "react";

type Props = {
  enabled: boolean;
};

export function CameraPreview({ enabled }: Props) {
  const videoRef = useRef<HTMLVideoElement>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!enabled) return;
    let stream: MediaStream | null = null;
    let cancelled = false;

    navigator.mediaDevices
      ?.getUserMedia({ video: { facingMode: "user" }, audio: false })
      .then((s) => {
        if (cancelled) {
          s.getTracks().forEach((t) => t.stop());
          return;
        }
        stream = s;
        if (videoRef.current) {
          videoRef.current.srcObject = s;
          void videoRef.current.play();
        }
      })
      .catch(() => setError("Kamera önizlemesi açılamadı."));

    return () => {
      cancelled = true;
      stream?.getTracks().forEach((t) => t.stop());
    };
  }, [enabled]);

  if (!enabled) return null;
  return (
    <div className="camera-preview">
      <video ref={videoRef} playsInline muted className="camera-video" />
      {error && <p className="hint">{error}</p>}
      <p className="hint">Önizleme yerel; kareler sunucuya gönderilmez (V-02).</p>
    </div>
  );
}