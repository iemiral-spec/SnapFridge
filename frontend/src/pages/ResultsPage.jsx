// Tarif önerileri: en iyi eşleşme büyük kartta. Sahibi: Ahmet İlker (arayüz) + İdil (eşleştirme).
import { useEffect, useState } from "react";
import { Link, Navigate, useLocation } from "react-router-dom";
import { api } from "../api.js";
import RecipePhoto from "../components/RecipePhoto.jsx";
import { tr } from "../labels.js";
import { loadSelection } from "../selection.js";

const FILTERS = [
  { label: "Tümü", max: Infinity },
  { label: "En çok 2 eksik", max: 2 },
  { label: "Eksiksiz", max: 0 },
];

function RecipeCard({ r, big }) {
  const total = r.matched.length + r.missing.length;
  return (
    <Link to={`/recipes/${r.id}`}
      className={`group flex overflow-hidden rounded-3xl bg-enamel transition hover:shadow-xl ${big ? "flex-col sm:col-span-2 md:flex-row lg:col-span-3" : "sm:flex-col"}`}>
      <RecipePhoto recipe={r} small={!big} className={big ? "h-60 w-full md:h-80 md:w-1/2" : "w-32 shrink-0 self-stretch sm:h-44 sm:w-full"} />
      <div className={`min-w-0 flex-1 ${big ? "p-5 sm:p-8 md:self-center" : "p-4"}`}>
        {big && <p className="mb-2 font-medium text-tomato">Dolabınıza en uygun tarif</p>}
        <h2 className={`leading-tight group-hover:underline group-hover:decoration-2 group-hover:underline-offset-4 ${big ? "text-3xl sm:text-4xl" : "text-lg"}`}>{r.title}</h2>
        <p className={`mt-2 inline-block rounded-full px-2.5 py-0.5 text-sm font-semibold ${r.missing.length ? "bg-ice" : "bg-herb text-white"}`}>
          {r.missing.length ? `${total} malzemeden ${r.matched.length} tanesi var` : "Hepsi var!"}
        </p>
        <p className={`mt-2 text-sm text-herb ${big ? "sm:text-base" : "line-clamp-2"}`}>✓ {r.matched.map(tr).join(", ")}</p>
        {r.missing.length > 0 && (
          <p className={`mt-0.5 text-sm text-ink-soft ${big ? "sm:text-base" : "line-clamp-2"}`}><b className="font-semibold">Eksik:</b> {r.missing.map(tr).join(", ")}</p>
        )}
      </div>
    </Link>
  );
}

export default function ResultsPage() {
  const ingredients = useLocation().state?.ingredients ?? loadSelection();
  const [recipes, setRecipes] = useState(null);
  const [error, setError] = useState("");
  const [filter, setFilter] = useState(FILTERS[0]);

  const key = ingredients.join("|");
  useEffect(() => {
    if (ingredients.length) api.match(ingredients).then(setRecipes).catch((e) => setError(e.message));
  }, [key]); // eslint-disable-line react-hooks/exhaustive-deps

  if (!ingredients.length) return <Navigate to="/" replace />;
  if (error) return <p role="alert" className="notice bg-tomato-light text-tomato-dark">{error}</p>;
  if (recipes?.length === 0)
    return (
      <div className="panel mx-auto max-w-lg text-center">
        <p className="mb-4 text-lg">Bu malzemelerle eşleşen tarif bulamadık.</p>
        <Link to="/" className="btn-primary">Malzeme ekleyin</Link>
      </div>
    );

  const shown = recipes?.filter((r) => r.missing.length <= filter.max);
  return (
    <div className="space-y-5">
      <div>
        <Link to="/" className="font-medium text-ink-soft hover:text-ink">← Malzemelere dön</Link>
        <h1 className="mt-3 text-4xl font-extrabold">Önerilen tarifler</h1>
      </div>
      {!recipes ? (
        <div role="status" className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          <span className="sr-only">Tarifler aranıyor…</span>
          <div className="h-80 animate-pulse rounded-3xl bg-enamel sm:col-span-2 lg:col-span-3" />
          {[1, 2, 3].map((i) => <div key={i} className="h-40 animate-pulse rounded-3xl bg-enamel sm:h-72" />)}
        </div>
      ) : (
        <>
          <div className="flex flex-wrap gap-2">
            {FILTERS.map((f) => (
              <button key={f.label} onClick={() => setFilter(f)} aria-pressed={f === filter}
                className={`min-h-[2.6rem] whitespace-nowrap rounded-full px-4 text-[.95rem] font-medium ${f === filter ? "bg-ink text-white" : "bg-enamel hover:bg-white"}`}>
                {f.label} ({recipes.filter((r) => r.missing.length <= f.max).length})
              </button>
            ))}
          </div>
          {shown.length === 0 && <p className="text-ink-soft">Bu filtreye uyan tarif yok. “Tümü”nü seçin ya da dolaba birkaç malzeme daha ekleyin.</p>}
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {shown.map((r, i) => <RecipeCard key={r.id} r={r} big={i === 0} />)}
          </div>
        </>
      )}
    </div>
  );
}
