// Malzeme seçimi: "emin değil" bölümü, arama kutusu ve gruplanmış ortak malzemeler.
// Sahibi: Ahmet İlker (WBS-4.2).
import { useEffect, useState } from "react";
import { api } from "../api.js";
import { GROUPS, searchTr } from "../labels.js";
import Tag from "./Tag.jsx";

export default function IngredientPicker({ common, unsure, selected, onToggle }) {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState([]);
  const [searching, setSearching] = useState(false);

  useEffect(() => {
    const q = query.trim();
    if (!q) { setResults([]); setSearching(false); return; }
    let stale = false;
    setSearching(true);
    const t = setTimeout(async () => {
      // Türkçe karşılıklar (ör. "pancar") + veritabanındaki İngilizce adlar (ör. "tahini")
      const local = searchTr(q);
      const remote = await api.searchIngredients(q).catch(() => []);
      if (stale) return;
      setResults([...new Set([...local, ...remote])].slice(0, 30));
      setSearching(false);
    }, 250);
    return () => { stale = true; clearTimeout(t); };
  }, [query]);

  const tags = (names, variant) => names.map((i) => (
    <Tag key={i} label={i} variant={variant} selected={selected.has(i)} onClick={() => onToggle(i)} />
  ));
  const known = new Set(GROUPS.flatMap((g) => Object.keys(g.items)));
  const groups = [
    ...GROUPS.map((g) => ({ title: g.title, names: common.filter((i) => i in g.items) })),
    { title: "Diğer", names: common.filter((i) => !known.has(i)) },
  ].filter((g) => g.names.length);

  return (
    <div className="space-y-6">
      {unsure.length > 0 && (
        <section className="rounded-3xl bg-lamp-light p-5">
          <h3 className="mb-3 text-lg">Emin değiliz, var mı? (dokunup ekleyin)</h3>
          <div className="flex flex-wrap gap-2">{tags(unsure, "unsure")}</div>
        </section>
      )}
      <section>
        <label htmlFor="malzeme-ara" className="mb-2 block font-display text-lg font-bold">Malzeme ara</label>
        <input id="malzeme-ara" type="search" value={query} onChange={(e) => setQuery(e.target.value)}
          placeholder="ör. pancar, tahini, kekik…" className="field" />
        {query.trim() && (
          <div className="mt-3 flex flex-wrap gap-2" aria-live="polite">
            {tags(results)}
            {!searching && results.length === 0 && <span className="text-sm text-ink-soft">“{query.trim()}” bulunamadı. Başka bir adla deneyin.</span>}
          </div>
        )}
      </section>
      {groups.map((g) => (
        <section key={g.title}>
          <h3 className="mb-2.5 text-lg">{g.title}</h3>
          <div className="flex flex-wrap gap-2">{tags(g.names)}</div>
        </section>
      ))}
    </div>
  );
}
