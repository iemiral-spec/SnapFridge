// Pişirme modu: tam ekran, tek adım, büyük yazı. Ekran kapanmaz (tarayıcı destekliyorsa).
import { useEffect, useRef, useState } from "react";

export default function CookMode({ title, steps, onClose }) {
  const dialog = useRef(null);
  const [n, setN] = useState(0);
  const last = n === steps.length - 1;

  useEffect(() => {
    dialog.current.showModal();
    let lock, closed = false;
    navigator.wakeLock?.request("screen").then((l) => { closed ? l.release() : (lock = l); }).catch(() => {});
    return () => { closed = true; lock?.release(); };
  }, []);

  const onKeyDown = (e) => {
    if (e.key === "ArrowRight" && !last) setN(n + 1);
    if (e.key === "ArrowLeft" && n > 0) setN(n - 1);
  };

  return (
    <dialog ref={dialog} onClose={onClose} onKeyDown={onKeyDown} aria-label={`${title}, pişirme modu`}
      className="!m-0 h-dvh max-h-none w-screen max-w-none bg-ink p-0 text-white">
      <div className="mx-auto flex h-full max-w-3xl flex-col p-6 sm:p-10">
        <div className="flex items-center justify-between gap-4">
          <p className="truncate text-white/75">{title}</p>
          <button type="button" onClick={() => dialog.current.close()} className="rounded-xl px-3 py-2 font-semibold outline-white hover:bg-white/10">Kapat</button>
        </div>
        <div className="flex flex-1 flex-col justify-center gap-5 overflow-y-auto py-6" aria-live="polite">
          <p className="font-display text-xl font-bold text-lamp">Adım {n + 1} / {steps.length}</p>
          <p className="text-2xl font-medium leading-snug sm:text-4xl sm:leading-snug">{steps[n]}</p>
        </div>
        <div className="mb-5 h-1.5 overflow-hidden rounded-full bg-white/20">
          <div className="h-full rounded-full bg-lamp transition-all" style={{ width: `${((n + 1) / steps.length) * 100}%` }} />
        </div>
        <div className="flex gap-3">
          <button type="button" onClick={() => setN(n - 1)} disabled={n === 0} className="btn flex-1 bg-white/10 text-white outline-white">Önceki</button>
          <button type="button" onClick={() => (last ? dialog.current.close() : setN(n + 1))} className="btn flex-[2] bg-lamp text-ink outline-white">
            {last ? "Bitti, afiyet olsun" : "Sonraki adım"}
          </button>
        </div>
      </div>
    </dialog>
  );
}
