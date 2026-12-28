// İlk kullanım rehberi (UC-11, FR-29). Yeni kullanıcıya malzeme ekranında
// 3 kısa kart gösterir. Her adımda atlanabilir; üst çubuktaki (?) ile tekrar açılır.
// Bir kez bitirilince/atlanınca bu tarayıcıda kendiliğinden bir daha açılmaz.
import { useState } from "react";

const KEY = "snapfridge:guide-done";

export const guideDone = () => {
  try { return localStorage.getItem(KEY) === "1"; } catch { return false; } // depolama yoksa tekrar görünebilir
};

const markDone = () => {
  try { localStorage.setItem(KEY, "1"); } catch { /* gizli sekme vb. */ }
};

export const STEPS = [
  {
    icon: "📷",
    title: "1. Buzdolabının fotoğrafını çekin",
    text: "Yeşil \"Fotoğraf çek / yükle\" düğmesine dokunun. Fotoğraftaki malzemeleri biz buluruz. Fotoğraf saklanmaz. İsterseniz bu adımı atlayıp malzemeleri kendiniz seçebilirsiniz.",
  },
  {
    icon: "✅",
    title: "2. Malzemeleri kontrol edin",
    text: "Bulunanlar yeşil görünür. Yanlış olana dokunup çıkarın. Sarı kesik çizgili olanlar \"emin değiliz\" demek: sizde varsa dokunup ekleyin. Eksik olanı arama kutusuna Türkçe yazın (ör. \"domates\").",
  },
  {
    icon: "🍳",
    title: "3. Tarifleri bulun",
    text: "Alttaki \"… malzemeyle tarif bul\" düğmesine basın. Elinizdekilere en uygun tarifler önce gelir, eksik malzemeler kırmızıyla yazılır. Beğendiğiniz tarifi ☆ ile favorilere ekleyebilirsiniz.",
  },
];

export default function FirstUseGuide({ onClose }) {
  const [step, setStep] = useState(0);
  const last = step === STEPS.length - 1;
  const close = () => { markDone(); onClose(); };
  const s = STEPS[step];

  return (
    <div className="fixed inset-0 z-50 bg-black/40 flex items-end sm:items-center justify-center p-4" role="dialog" aria-modal="true" aria-labelledby="guide-title">
      <div className="bg-white rounded-2xl shadow-xl w-full max-w-sm p-5 space-y-4">
        <div className="flex items-center justify-between">
          <span className="text-xs font-medium text-emerald-700">Nasıl kullanılır? · {step + 1}/{STEPS.length}</span>
          <button onClick={close} className="text-sm text-slate-500 underline">Atla</button>
        </div>
        <div className="text-5xl text-center" aria-hidden="true">{s.icon}</div>
        <h2 id="guide-title" className="text-lg font-bold">{s.title}</h2>
        <p className="text-sm text-slate-600 leading-relaxed">{s.text}</p>
        <div className="flex items-center gap-2">
          <div className="flex gap-1.5 flex-1" aria-hidden="true">
            {STEPS.map((_, n) => <span key={n} className={`h-2 rounded-full ${n === step ? "w-5 bg-emerald-600" : "w-2 bg-slate-300"}`} />)}
          </div>
          {step > 0 && <button onClick={() => setStep(step - 1)} className="px-3 py-2 text-sm text-slate-600">Geri</button>}
          <button onClick={() => (last ? close() : setStep(step + 1))} className="bg-emerald-600 text-white rounded-xl px-4 py-2 font-medium active:bg-emerald-700">
            {last ? "Başla" : "İleri"}
          </button>
        </div>
      </div>
    </div>
  );
}
