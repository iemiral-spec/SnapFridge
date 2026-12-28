// Açık buzdolabı: seçilen malzemeler raflara dizilir, analiz sırasında fotoğraf taranır.
import { tr } from "../labels.js";
import Food from "./Food.jsx";

const PER_SHELF = 4;

export default function Fridge({ items, photo, busy, onRemove, children }) {
  const cells = Math.max(PER_SHELF * 2, Math.ceil(items.length / PER_SHELF) * PER_SHELF);
  return (
    <div className="fridge">
      <div className="fridge-inside px-3 pb-4">
        <div className="fridge-lamp" />
        {busy && photo ? (
          <div className="relative mt-6 h-[13.5rem] overflow-hidden rounded-2xl" role="status">
            <img src={photo} alt="Yüklenen fotoğraf" className="h-full w-full object-cover" />
            <div className="scan absolute inset-x-0 h-10 bg-gradient-to-b from-transparent via-lamp/80 to-transparent" />
            <p className="absolute inset-x-0 bottom-0 bg-ink/75 px-4 py-2.5 text-center text-sm font-medium text-white">
              Fotoğraf inceleniyor… 10-20 saniye sürebilir
            </p>
          </div>
        ) : (
          <div className="relative grid grid-cols-4 pt-2">
            {Array.from({ length: cells }, (_, i) => {
              const name = items[i];
              return (
                <div key={name || `bos-${i}`} className="shelf">
                  {name && (
                    <button type="button" onClick={() => onRemove(name)} title="Dolaptan çıkar"
                      className="drop group flex w-full flex-col items-center gap-1 rounded-xl px-0.5 pt-1"
                      style={{ animationDelay: `${(i % 8) * 45}ms` }}>
                      <span className="flex text-[2.5rem] drop-shadow-sm transition group-hover:-translate-y-1"><Food name={name} /></span>
                      <span className="line-clamp-2 text-center text-xs font-medium leading-tight group-hover:line-through">
                        <span className="sr-only">✓ </span>{tr(name)}
                      </span>
                    </button>
                  )}
                </div>
              );
            })}
            {items.length === 0 && (
              <p className="absolute inset-x-6 top-9 text-center text-ink-soft">Raflar boş. Fotoğraf çekin ya da listeden malzeme ekleyin.</p>
            )}
          </div>
        )}
        <div className="mt-5">{children}</div>
      </div>
    </div>
  );
}
