// Favori tarifler. Sahibi: Umut (WBS-5.2).
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api.js";
import RecipePhoto from "../components/RecipePhoto.jsx";

export default function FavoritesPage() {
  const [favs, setFavs] = useState(null);
  const [error, setError] = useState("");
  useEffect(() => { api.favorites().then(setFavs).catch((e) => setError(e.message)); }, []);

  const remove = async (id) => {
    setError("");
    try {
      await api.removeFavorite(id);
      setFavs((f) => f.filter((r) => r.id !== id));
    } catch (e) { setError(e.message); }
  };

  return (
    <div className="space-y-5">
      <h1 className="text-4xl font-extrabold">Favorilerim</h1>
      {error && <p role="alert" className="notice bg-tomato-light text-tomato-dark">{error}</p>}
      {!favs && !error && <p role="status" className="text-ink-soft">Favoriler açılıyor…</p>}
      {favs?.length === 0 && (
        <div className="panel max-w-lg space-y-4">
          <p className="text-lg">Henüz favori tarifiniz yok.</p>
          <p className="text-ink-soft">Bir tarifi açıp “Favorile”ye dokunun, burada dursun.</p>
          <Link to="/" className="btn-primary">Tarif bul</Link>
        </div>
      )}
      <ul className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {favs?.map((r) => (
          <li key={r.id} className="flex flex-col overflow-hidden rounded-3xl bg-enamel">
            <Link to={`/recipes/${r.id}`} className="group flex-1">
              <RecipePhoto recipe={r} small className="h-44 w-full" />
              <h2 className="px-4 pt-4 text-lg leading-tight group-hover:underline group-hover:underline-offset-4">{r.title}</h2>
            </Link>
            <button onClick={() => remove(r.id)} aria-label={`Kaldır: ${r.title}`} className="self-start px-4 py-3 text-sm font-medium text-tomato-dark underline underline-offset-4">Kaldır</button>
          </li>
        ))}
      </ul>
    </div>
  );
}
