// Ana akış: fotoğraf yükle (isteğe bağlı) → malzemeleri düzelt → tarif bul.
// Sahibi: Ahmet İlker (WBS-4.2), entegrasyon: Biray (WBS-5.1).
import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../api.js";
import { shrink } from "../photo.js";
import { loadSelection, saveSelection } from "../selection.js";
import Fridge from "../components/Fridge.jsx";
import IngredientPicker from "../components/IngredientPicker.jsx";

export default function AnalyzePage() {
  const [common, setCommon] = useState([]);
  const [unsure, setUnsure] = useState([]);
  const [selected, setSelected] = useState(() => new Set(loadSelection()));
  const [preview, setPreview] = useState(null);
  const [found, setFound] = useState(null); // son fotoğrafta bulunan malzeme sayısı
  const [demo, setDemo] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const navigate = useNavigate();

  useEffect(() => { api.commonIngredients().then(setCommon).catch((e) => setError(e.message)); }, []);
  useEffect(() => { saveSelection([...selected]); }, [selected]);
  useEffect(() => () => preview && URL.revokeObjectURL(preview), [preview]);

  const toggle = (name) => setSelected((prev) => {
    const next = new Set(prev);
    next.has(name) ? next.delete(name) : next.add(name);
    return next;
  });

  const onPhoto = async (e) => {
    const input = e.target;
    const file = input.files?.[0];
    if (!file) return;
    setError(""); setFound(null); setDemo(false); setUnsure([]); setBusy(true);
    setPreview(URL.createObjectURL(file));
    try {
      const res = await api.recognize(await shrink(file));
      setSelected((prev) => new Set([...prev, ...res.sure]));
      setUnsure(res.unsure);
      setFound(res.sure.length);
      setDemo(res.demo);
    } catch (err) {
      setError(err.message);
    } finally { setBusy(false); input.value = ""; }
  };

  const findRecipes = () => navigate("/results", { state: { ingredients: [...selected] } });

  return (
    <div className="grid gap-8 pb-28 lg:grid-cols-[27rem_1fr] lg:gap-12">
      <section className="space-y-4 lg:sticky lg:top-24 lg:self-start">
        <h1 className="text-4xl font-extrabold">Buzdolabında ne var?</h1>
        <div className="flex items-baseline justify-between">
          <h2 className="font-sans text-base font-medium tracking-normal text-ink-soft">Seçili malzemeler ({selected.size})</h2>
          {selected.size > 0 && <button onClick={() => { setSelected(new Set()); setUnsure([]); }} className="py-1 text-sm font-medium underline underline-offset-4">Temizle</button>}
        </div>
        <Fridge items={[...selected]} photo={preview} busy={busy} onRemove={toggle}>
          <label className={`btn-primary w-full py-3.5 text-lg focus-within:outline focus-within:outline-[3px] focus-within:outline-offset-2 focus-within:outline-ink ${busy ? "opacity-60" : "cursor-pointer"}`}>
            <svg viewBox="0 0 24 24" className="h-6 w-6" fill="none" stroke="currentColor" strokeWidth="2" strokeLinejoin="round" aria-hidden="true">
              <path d="M4 7h3l2-3h6l2 3h3a1 1 0 0 1 1 1v11a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V8a1 1 0 0 1 1-1Z" /><circle cx="12" cy="13" r="4" />
            </svg>
            {busy ? "İnceleniyor…" : preview ? "Başka fotoğraf çek" : "Dolabın fotoğrafını çek"}
            <input type="file" accept="image/jpeg,image/png" className="sr-only" onChange={onPhoto} disabled={busy} />
          </label>
        </Fridge>
        <div aria-live="polite" className="space-y-3">
          {found !== null && !demo && (
            <p className="notice bg-herb-light text-herb">
              {found > 0 ? `${found} malzeme bulundu ve raflara eklendi. Yanlış olana dokunup çıkarın.` : "Fotoğrafta tanıdık bir malzeme bulamadık. Listeden seçebilirsiniz."}
            </p>
          )}
          {demo && (
            <p className="notice bg-lamp-light text-lamp-dark">
              <b>Demo modu:</b> fotoğraf gerçekten incelenmedi, örnek malzemeler eklendi. Gerçek tanıma için sunucuda
              <code className="mx-1">VISION_PROVIDER=gemini</code>ve bir API anahtarı ayarlanmalı.
            </p>
          )}
          {error && <p role="alert" className="notice bg-tomato-light text-tomato-dark">{error}</p>}
        </div>
      </section>

      <IngredientPicker common={common} unsure={unsure} selected={selected} onToggle={toggle} />

      <div className="fixed inset-x-0 bottom-0 z-10 border-t border-glass/70 bg-enamel px-4 pb-[max(.75rem,env(safe-area-inset-bottom))] pt-3">
        <button onClick={findRecipes} disabled={selected.size === 0 || busy}
          className="btn mx-auto flex w-full max-w-xl bg-ink py-3.5 text-lg text-white hover:bg-black">
          {selected.size === 0 ? "Malzeme seçin" : `${selected.size} malzemeyle tarif bul`}
        </button>
      </div>
    </div>
  );
}
