import { useEffect, useState } from "react";
import { Link, Navigate, NavLink, Route, Routes, useLocation, useNavigate, useNavigationType } from "react-router-dom";
import { api, auth } from "./api.js";
import { saveSelection } from "./selection.js";
import LoginPage from "./pages/LoginPage.jsx";
import AnalyzePage from "./pages/AnalyzePage.jsx";
import ResultsPage from "./pages/ResultsPage.jsx";
import RecipePage from "./pages/RecipePage.jsx";
import FavoritesPage from "./pages/FavoritesPage.jsx";
import AdminPage from "./pages/AdminPage.jsx";

function RequireLogin({ children }) {
  return auth.token ? children : <Navigate to="/login" replace />;
}

const navClass = ({ isActive }) =>
  `rounded-xl px-2.5 py-2 text-[.95rem] font-medium sm:px-3 ${isActive ? "bg-ice text-ink" : "text-ink-soft hover:text-ink"}`;

export default function App() {
  const { pathname } = useLocation();
  const navType = useNavigationType();
  const navigate = useNavigate(); // adres değişince yeniden çizer: girişten sonra menü görünür
  const token = auth.token;
  const [me, setMe] = useState(null);

  useEffect(() => {
    setMe(null);
    if (token) api.me().then(setMe).catch(() => {});
  }, [token]);

  // Yeni sayfa baştan açılır; geri tuşunda tarayıcı eski konuma döner.
  useEffect(() => { if (navType !== "POP") window.scrollTo(0, 0); }, [pathname, navType]);

  const logout = () => { auth.set(null); saveSelection([]); navigate("/login"); };

  return (
    <div className="min-h-dvh">
      {token && (
        <header className="sticky top-0 z-20 border-b border-glass/70 bg-enamel">
          <nav className="mx-auto flex max-w-6xl items-center gap-0.5 px-3 py-2 sm:gap-1 sm:px-6" aria-label="Ana menü">
            <Link to="/" aria-label="SnapFridge ana sayfa" className="mr-1 flex items-center gap-2 rounded-xl p-1.5 font-display text-xl font-extrabold sm:mr-4">
              <svg viewBox="0 0 20 28" className="h-7" aria-hidden="true">
                <rect width="20" height="28" rx="5" fill="#D2361D" />
                <path d="M0 10h20M5 4v3M5 14v5" stroke="#fff" strokeWidth="2" strokeLinecap="round" />
              </svg>
              <span className="hidden sm:inline">SnapFridge</span>
            </Link>
            <NavLink to="/" end className={navClass}>Malzemeler</NavLink>
            <NavLink to="/favorites" className={navClass}>Favoriler</NavLink>
            {me?.is_admin && <NavLink to="/admin" className={navClass}>Yönetim</NavLink>}
            <button onClick={logout} className="ml-auto rounded-xl px-2.5 py-2 text-[.95rem] text-ink-soft hover:text-ink">Çıkış</button>
          </nav>
        </header>
      )}
      <main className="mx-auto max-w-6xl px-4 py-6 sm:px-6 sm:py-8">
        <Routes>
          <Route path="/login" element={token ? <Navigate to="/" replace /> : <LoginPage />} />
          <Route path="/" element={<RequireLogin><AnalyzePage /></RequireLogin>} />
          <Route path="/results" element={<RequireLogin><ResultsPage /></RequireLogin>} />
          <Route path="/recipes/:id" element={<RequireLogin><RecipePage /></RequireLogin>} />
          <Route path="/favorites" element={<RequireLogin><FavoritesPage /></RequireLogin>} />
          <Route path="/admin" element={<RequireLogin><AdminPage me={me} /></RequireLogin>} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
    </div>
  );
}
