// Giriş / kayıt: kapalı buzdolabı kapağı, form mıknatıslı not kâğıdında.
// Sahibi: Ahmet İlker (arayüz) + Biray (backend).
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../api.js";

export default function LoginPage() {
  const [mode, setMode] = useState("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const navigate = useNavigate();
  const isLogin = mode === "login";

  const submit = async (e) => {
    e.preventDefault();
    setError(""); setBusy(true);
    try {
      if (!isLogin) await api.register(email, password);
      await api.login(email, password);
      navigate("/");
    } catch (err) { setError(err.message); setBusy(false); }
  };

  return (
    <div className="door mx-auto grid max-w-5xl gap-8 px-6 pb-10 pt-8 sm:px-12 md:min-h-[38rem] md:grid-cols-[1.15fr_1fr] md:items-center md:gap-14 md:py-14 md:pr-20">
      <div aria-hidden="true" className="absolute right-5 top-1/3 hidden h-52 w-3.5 rounded-full bg-gradient-to-r from-glass to-ink-soft/60 shadow-lg md:block" />
      <div>
        <p className="mb-5 font-display text-xl font-extrabold text-tomato sm:mb-10">SnapFridge</p>
        <h1 className="text-[2.6rem] font-extrabold leading-[1.02] sm:text-6xl">Dolapta ne varsa akşam yemeği o.</h1>
        <p className="mt-4 max-w-md text-lg text-ink-soft">Buzdolabının fotoğrafını çek. Malzemeleri tanıyalım, elindekilerle yapabileceğin tarifleri gösterelim.</p>
        <div aria-hidden="true" className="mt-8 hidden gap-3 md:flex">
          {["🍅", "🥕", "🧀", "🍋"].map((e, i) => (
            <span key={e} className="magnet h-14 w-14 !bg-white text-3xl" style={{ transform: `translateY(${[0, 10, -4, 7][i]}px) rotate(${[-8, 5, -3, 9][i]}deg)` }}>{e}</span>
          ))}
        </div>
      </div>
      <form onSubmit={submit} className="note relative space-y-4 rounded-md p-6 pt-9 sm:p-8 sm:pt-10 md:-rotate-1">
        <span aria-hidden="true" className="magnet absolute -top-4 left-1/2 h-9 w-9 -translate-x-1/2" />
        <h2 className="text-2xl">{isLogin ? "Giriş yap" : "Hesap oluştur"}</h2>
        <label className="block">
          <span className="mb-1 block text-sm font-medium">E-posta adresi</span>
          <input type="email" required autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="E-posta" className="field" />
        </label>
        <label className="block">
          <span className="mb-1 block text-sm font-medium">Şifre</span>
          <input type="password" required minLength={6} autoComplete={isLogin ? "current-password" : "new-password"} value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Şifre (en az 6)" className="field" />
        </label>
        {error && <p role="alert" className="notice bg-tomato-light text-tomato-dark">{error}</p>}
        <button disabled={busy} className="btn-primary w-full">{busy ? "Bekleyin…" : isLogin ? "Giriş" : "Kayıt ol"}</button>
        <button type="button" onClick={() => { setMode(isLogin ? "register" : "login"); setError(""); }} className="py-1 font-medium underline underline-offset-4">
          {isLogin ? "Hesabın yok mu? Kayıt ol" : "Hesabın var mı? Giriş yap"}
        </button>
      </form>
    </div>
  );
}
