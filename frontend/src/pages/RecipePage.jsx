// Tarif detayı + favori + pişirme modu. Sahibi: Ahmet İlker (arayüz), Umut (favoriler, WBS-5.2).
import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { api } from "../api.js";
import CookMode from "../components/CookMode.jsx";
import RecipePhoto from "../components/RecipePhoto.jsx";
import { STAPLES, tr } from "../labels.js";
import { loadSelection } from "../selection.js";

// Tarif metnini adımlara böler (veri setinde adımlar satır satır ya da "STEP 1" diye yazılı).
function toSteps(text) {
  const clean = (parts) => parts
    .map((s) => s.replace(/^\s*(step\s*\d+[:.)]?|\d+[.)])\s*/i, "").trim())
    .filter((s) => s.length > 2 && !/^step\s*\d*$/i.test(s));
  const lines = clean(text.split(/\r?\n|(?=STEP \d+)/i));
  // Tek paragraf yazılmış tarifler cümlelere bölünür.
  return lines.length > 1 ? lines : clean(text.replace(/([.!?])\s+(?=[A-ZÇĞİÖŞÜ])/g, "$1\n").split("\n"));
}

export default function RecipePage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [recipe, setRecipe] = useState(null);
  const [isFav, setIsFav] = useState(false);
  const [error, setError] = useState("");
  const [translating, setTranslating] = useState(false);
  const [cooking, setCooking] = useState(false);
  const have = new Set(loadSelection());

  useEffect(() => {
    api.recipe(id).then(setRecipe).catch((e) => setError(e.message));
    api.favorites().then((f) => setIsFav(f.some((r) => String(r.id) === id))).catch(() => {});
  }, [id]);

  const toggleFav = async () => {
    setError("");
    try {
      isFav ? await api.removeFavorite(id) : await api.addFavorite(id);
      setIsFav(!isFav);
    } catch (e) { setError(e.message); }
  };

  const translate = async () => {
    setError(""); setTranslating(true);
    try { setRecipe(await api.translate(id)); } catch (e) { setError(e.message); } finally { setTranslating(false); }
  };

  const alert = error && <p role="alert" className="notice bg-tomato-light text-tomato-dark">{error}</p>;
  if (!recipe) return alert || <p role="status" className="text-ink-soft">Tarif açılıyor…</p>;

  const steps = toSteps(recipe.instructions);
  return (
    <article className="space-y-6">
      <button onClick={() => navigate(-1)} className="font-medium text-ink-soft hover:text-ink">← Geri</button>
      <header className="grid overflow-hidden rounded-[2rem] bg-enamel md:grid-cols-2">
        <RecipePhoto recipe={recipe} className="h-64 w-full sm:h-80 md:h-full md:max-h-[26rem]" />
        <div className="space-y-5 p-6 sm:p-10 md:self-center">
          <h1 className="text-4xl font-extrabold leading-[1.05] sm:text-5xl">{recipe.title}</h1>
          <div className="flex flex-wrap gap-3">
            {steps.length > 0 && <button onClick={() => setCooking(true)} className="btn-primary">Pişirmeye başla</button>}
            <button onClick={toggleFav} aria-pressed={isFav} className={isFav ? "btn bg-lamp text-ink" : "btn-quiet"}>{isFav ? "★ Favoride" : "☆ Favorile"}</button>
            {recipe.can_translate && (
              <button onClick={translate} disabled={translating} className="btn-quiet">{translating ? "Çevriliyor…" : "Türkçeye çevir"}</button>
            )}
          </div>
          {alert}
        </div>
      </header>

      <div className="grid gap-6 lg:grid-cols-[23rem_1fr] lg:items-start">
        <section className="panel">
          <h2 className="mb-3 text-2xl">Malzemeler</h2>
          <ul>
            {recipe.ingredients.map((i, n) => {
              const ok = have.has(i.name) || STAPLES.has(i.name);
              const name = tr(i.name);
              return (
                <li key={n} className="flex items-baseline gap-3 border-b border-glass/50 py-2.5 last:border-0">
                  <span className={`w-4 shrink-0 font-bold ${ok ? "text-herb" : "text-tomato"}`}>
                    <span aria-hidden="true">{ok ? "✓" : "✗"}</span><span className="sr-only">{ok ? "Var:" : "Eksik:"}</span>
                  </span>
                  <span className="flex-1 font-medium">
                    {name !== i.name ? name : i.label || i.name}
                    {i.label && name !== i.name && <span className="block text-sm font-normal text-ink-soft">{i.label}</span>}
                  </span>
                  <span className="max-w-[45%] text-right text-sm text-ink-soft">{i.measure}</span>
                </li>
              );
            })}
          </ul>
        </section>

        <section className="panel">
          <h2 className="mb-4 text-2xl">Yapılışı</h2>
          {steps.length === 0 && <p className="text-ink-soft">Bu tarif için yapılış yazılmamış.</p>}
          <ol className="space-y-5">
            {steps.map((s, n) => (
              <li key={n} className="flex gap-4">
                <span className="w-7 shrink-0 font-display text-2xl font-extrabold leading-7 text-tomato">{n + 1}</span>
                <p className="max-w-prose leading-7">{s}</p>
              </li>
            ))}
          </ol>
          {recipe.source === "themealdb" && <p className="mt-6 text-sm text-ink-soft">Kaynak: TheMealDB (themealdb.com)</p>}
        </section>
      </div>
      {cooking && <CookMode title={recipe.title} steps={steps} onClose={() => setCooking(false)} />}
    </article>
  );
}
