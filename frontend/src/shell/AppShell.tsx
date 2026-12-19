import type { ReactNode } from "react";

export type NavId = "home" | "library" | "history" | "profile" | "settings";

const LABELS: Record<NavId, string> = {
  home: "Ana sayfa",
  library: "Kütüphane",
  history: "Geçmiş",
  profile: "Profil",
  settings: "Ayarlar",
};

type Props = {
  active: NavId;
  onNavigate: (id: NavId) => void;
  children: ReactNode;
};

export function AppShell({ active, onNavigate, children }: Props) {
  return (
    <div className="shell-wrap">
      <header className="topbar">
        <div className="brand">
          <strong>Kinetiq Coach</strong>
          <span className="tagline">v2 · yerel misafir profili</span>
        </div>
        <nav className="nav" aria-label="Ana menü">
          {(Object.keys(LABELS) as NavId[]).map((id) => (
            <button
              key={id}
              type="button"
              className={id === active ? "nav-link active" : "nav-link"}
              onClick={() => onNavigate(id)}
            >
              {LABELS[id]}
            </button>
          ))}
        </nav>
      </header>
      <div className="shell">{children}</div>
    </div>
  );
}