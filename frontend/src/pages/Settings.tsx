import { useEffect, useState } from "react";
import { apiDelete, apiGet, apiPatch } from "../api/client";
import type { MeProfile } from "./types";

export function Settings() {
  const [name, setName] = useState("");
  const [locale, setLocale] = useState("tr");
  const [theme, setTheme] = useState("dark");
  const [units, setUnits] = useState("metric");
  const [message, setMessage] = useState<string | null>(null);

  useEffect(() => {
    apiGet<MeProfile>("/api/v1/me").then((me) => {
      const p = me.preferences;
      setName(p.display_name ?? "");
      setLocale(p.locale);
      setTheme(p.theme);
      setUnits(p.units);
      document.documentElement.dataset.theme = p.theme;
    });
  }, []);

  async function save() {
    setMessage(null);
    try {
      await apiPatch("/api/v1/me/preferences", {
        display_name: name,
        locale,
        theme,
        units,
      });
      document.documentElement.dataset.theme = theme;
      setMessage("Kaydedildi.");
    } catch (e) {
      setMessage(e instanceof Error ? e.message : "Kayıt başarısız");
    }
  }

  return (
    <section>
      <h2>Ayarlar</h2>
      <form
        className="form"
        onSubmit={(e) => {
          e.preventDefault();
          void save();
        }}
      >
        <label>
          Görünen ad
          <input value={name} onChange={(e) => setName(e.target.value)} maxLength={64} />
        </label>
        <label>
          Dil
          <select value={locale} onChange={(e) => setLocale(e.target.value)}>
            <option value="tr">Türkçe</option>
            <option value="en">English</option>
          </select>
        </label>
        <label>
          Tema
          <select value={theme} onChange={(e) => setTheme(e.target.value)}>
            <option value="dark">Koyu</option>
            <option value="light">Açık</option>
          </select>
        </label>
        <label>
          Birim
          <select value={units} onChange={(e) => setUnits(e.target.value)}>
            <option value="metric">Metrik</option>
            <option value="imperial">İmparatorluk</option>
          </select>
        </label>
        <button type="submit" className="primary">
          Kaydet
        </button>
      </form>
      {message && <p className="hint">{message}</p>}
      <section className="danger-zone">
        <h3>Gizlilik</h3>
        <p className="hint">Bu cihazdaki geçmiş, favoriler ve ayarları kalıcı olarak siler.</p>
        <button
          type="button"
          className="danger"
          onClick={() => {
            if (!confirm("Tüm yerel veriler silinsin mi?")) return;
            void apiDelete("/api/v1/me/data")
              .then(() => setMessage("Veriler silindi."))
              .catch((e) => setMessage(e instanceof Error ? e.message : "Silinemedi"));
          }}
        >
          Verilerimi sil
        </button>
      </section>
    </section>
  );
}