// Malzemenin resmi; resmi yoksa baş harfli kavanoz. Süs amaçlı, ekran okuyucu adı yanındaki yazıdan okur.
import { emoji, tr } from "../labels.js";

export default function Food({ name }) {
  const e = emoji(name);
  if (e) return <span aria-hidden="true" className="leading-none">{e}</span>;
  return (
    <span aria-hidden="true" className="relative mt-[.15em] grid h-[.9em] w-[.8em] place-items-center rounded-[.18em] bg-white/90 ring-1 ring-inset ring-glass before:absolute before:-top-[.13em] before:h-[.17em] before:w-[.62em] before:rounded-sm before:bg-tomato">
      <span className="font-display text-[.45em] font-bold leading-none text-ink">{tr(name)[0].toLocaleUpperCase("tr")}</span>
    </span>
  );
}
