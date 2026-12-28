// Tıklanabilir malzeme etiketi. Ad Türkçe gösterilir, değer İngilizce kalır.
import { tr } from "../labels.js";
import Food from "./Food.jsx";

export default function Tag({ label, selected, variant = "normal", onClick }) {
  const style = selected
    ? "bg-herb text-white ring-herb"
    : variant === "unsure"
      ? "bg-white text-lamp-dark ring-lamp hover:bg-lamp-light"
      : "bg-white text-ink ring-glass hover:ring-ink-soft";
  return (
    <button type="button" onClick={onClick} aria-pressed={selected}
      className={`inline-flex min-h-[2.6rem] items-center gap-1.5 rounded-full px-3.5 text-[.95rem] ring-1 ring-inset transition active:scale-95 ${style}`}>
      <span className="flex text-lg"><Food name={label} /></span>
      <span>{selected ? "✓ " : ""}{tr(label)}</span>
    </button>
  );
}
