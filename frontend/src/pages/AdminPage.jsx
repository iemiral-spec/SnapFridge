// Tarif yönetimi: ekle, düzenle, sil. Sahibi: İdil (WBS-6.1). Yetki sunucuda da kontrol edilir.
import { useEffect, useState } from "react";
import { api } from "../api.js";
import RecipePhoto from "../components/RecipePhoto.jsx";
import { fromTr, tr, TR_NAMES } from "../labels.js";

const EMPTY = { title: "", image_url: "", instructions: "", ingredients: [{ text: "", measure: "" }] };

function toForm(r) {
  return {
    id: r.id, title: r.title, image_url: r.image_url || "", instructions: r.instructions,
    // original: ad değiştirilmezse eşleştirme adı ve veri setindeki yazım aynen korunur
    ingredients: r.ingredients.map((i) => ({ text: i.label || tr(i.name), measure: i.measure, original: i })),
  };
}

function RecipeForm({ initial, onDone, onCancel }) {
  const [form, setForm] = useState(initial);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const set = (field) => (e) => setForm({ ...form, [field]: e.target.value });
  const setRow = (n, change) => setForm({ ...form, ingredients: form.ingredients.map((r, i) => (i === n ? { ...r, ...change } : r)) });

  const run = async (action, message) => {
    setError(""); setBusy(true);
    try { await action(); onDone(message); } catch (e) { setError(e.message); setBusy(false); }
  };

  const save = (e) => {
    e.preventDefault();
    const ingredients = form.ingredients.filter((r) => r.text.trim()).map((r) => (
      r.original
        ? { name: r.original.name, label: r.original.label, measure: r.measure.trim() }
        : { name: fromTr(r.text), measure: r.measure.trim() }
    ));
    if (!ingredients.length) { setError("En az bir malzeme ekleyin."); return; }
    const body = { title: form.title.trim(), image_url: form.image_url.trim() || null, instructions: form.instructions, ingredients };
    run(() => api.saveRecipe(form.id, body), `“${body.title}” kaydedildi.`);
  };

  const remove = () => {
    if (window.confirm(`“${initial.title}” silinsin mi? Kullanıcıların favorilerinden de kalkar.`))
      run(() => api.deleteRecipe(form.id), `“${initial.title}” silindi.`);
  };

  return (
    <form onSubmit={save} className="panel max-w-3xl space-y-5">
      <h2 className="text-2xl">{form.id ? "Tarifi düzenle" : "Yeni tarif"}</h2>
      <label className="block"><span className="mb-1 block font-medium">Tarif adı</span>
        <input required maxLength={255} value={form.title} onChange={set("title")} className="field" /></label>
      <label className="block"><span className="mb-1 block font-medium">Fotoğraf adresi (isteğe bağlı)</span>
        <input maxLength={500} value={form.image_url} onChange={set("image_url")} placeholder="https://…" className="field" /></label>
      <fieldset>
        <legend className="mb-1 font-medium">Malzemeler</legend>
        <datalist id="malzemeler">{TR_NAMES.map((n) => <option key={n} value={n} />)}</datalist>
        <div className="space-y-2">
          {form.ingredients.map((r, n) => (
            <div key={n} className="flex gap-2">
              <input list="malzemeler" maxLength={100} aria-label={`${n + 1}. malzeme`} placeholder="ör. domates" value={r.text}
                onChange={(e) => setRow(n, { text: e.target.value, original: undefined })} className="field min-w-0 flex-[2]" />
              <input maxLength={100} aria-label={`${n + 1}. malzemenin ölçüsü`} placeholder="ör. 2 adet" value={r.measure}
                onChange={(e) => setRow(n, { measure: e.target.value })} className="field min-w-0 flex-1" />
              <button type="button" aria-label={`${n + 1}. malzemeyi çıkar`} className="px-3 text-xl text-ink-soft hover:text-tomato"
                onClick={() => setForm({ ...form, ingredients: form.ingredients.filter((_, i) => i !== n) })}>×</button>
            </div>
          ))}
        </div>
        <button type="button" onClick={() => setForm({ ...form, ingredients: [...form.ingredients, { text: "", measure: "" }] })}
          className="mt-2 py-1 font-medium underline underline-offset-4">Malzeme ekle</button>
      </fieldset>
      <label className="block"><span className="mb-1 block font-medium">Yapılışı (her adım yeni satırda)</span>
        <textarea rows={8} value={form.instructions} onChange={set("instructions")} className="field" /></label>
      {error && <p role="alert" className="notice bg-tomato-light text-tomato-dark">{error}</p>}
      <div className="flex flex-wrap gap-3">
        <button disabled={busy} className="btn-primary">{busy ? "Bekleyin…" : "Kaydet"}</button>
        <button type="button" onClick={onCancel} className="btn-quiet">Vazgeç</button>
        {form.id && <button type="button" onClick={remove} disabled={busy} className="btn ml-auto text-tomato-dark hover:bg-tomato-light">Tarifi sil</button>}
      </div>
    </form>
  );
}

export default function AdminPage({ me }) {
  const [query, setQuery] = useState("");
  const [recipes, setRecipes] = useState(null);
  const [form, setForm] = useState(null);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const isAdmin = me?.is_admin;

  useEffect(() => {
    if (!isAdmin || form) return;
    let stale = false;
    const t = setTimeout(() => {
      api.adminRecipes(query)
        .then((r) => { if (!stale) { setRecipes(r); setError(""); } })
        .catch((e) => { if (!stale) setError(e.message); });
    }, query ? 250 : 0);
    return () => { stale = true; clearTimeout(t); };
  }, [query, isAdmin, form]);

  if (!me) return <p role="status" className="text-ink-soft">Yetki kontrol ediliyor…</p>;
  if (!isAdmin) return <p className="panel max-w-lg">Bu sayfa yalnızca yöneticilere açık.</p>;

  const edit = (id) => { setMessage(""); api.recipe(id).then((r) => { setForm(toForm(r)); window.scrollTo(0, 0); }).catch((e) => setError(e.message)); };

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-4xl font-extrabold">Tarif yönetimi</h1>
        {!form && <button onClick={() => { setMessage(""); setForm(EMPTY); }} className="btn-primary">Yeni tarif</button>}
      </div>
      {message && <p role="status" className="notice bg-herb-light text-herb">{message}</p>}
      {error && <p role="alert" className="notice bg-tomato-light text-tomato-dark">{error}</p>}
      {form ? (
        <RecipeForm key={form.id || "yeni"} initial={form} onCancel={() => setForm(null)} onDone={(m) => { setMessage(m); setForm(null); }} />
      ) : (
        <>
          <input type="search" aria-label="Tarif ara" placeholder="Tarif adı ara" value={query} onChange={(e) => setQuery(e.target.value)} className="field max-w-lg" />
          {recipes?.length === 0 && <p className="text-ink-soft">Bu adla tarif yok.</p>}
          <ul className="grid gap-2 lg:grid-cols-2">
            {recipes?.map((r) => (
              <li key={r.id}>
                <button onClick={() => edit(r.id)} className="flex w-full items-center gap-4 rounded-2xl bg-enamel p-2.5 text-left hover:bg-white">
                  <RecipePhoto recipe={r} small className="h-14 w-14 shrink-0 rounded-xl !text-xl" />
                  <span className="min-w-0 flex-1 truncate font-medium">{r.title}</span>
                  <span className="pr-2 text-sm text-ink-soft">Düzenle</span>
                </button>
              </li>
            ))}
          </ul>
          {recipes?.length === 50 && <p className="text-sm text-ink-soft">İlk 50 tarif gösteriliyor. Diğerleri için arayın.</p>}
        </>
      )}
    </div>
  );
}
