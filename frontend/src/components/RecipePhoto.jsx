// Tarif fotoğrafı; yoksa boş raf.
export default function RecipePhoto({ recipe, small, className = "" }) {
  const url = recipe.image_url;
  if (!url) return <div aria-hidden="true" className={`fridge-inside grid place-items-center text-4xl ${className}`}>🍳</div>;
  // TheMealDB görsellerinin küçük boyu var; listede daha hızlı yüklenir.
  const src = small && url.includes("themealdb.com") ? `${url}/medium` : url;
  return <img src={src} alt={recipe.title} loading={small ? "lazy" : "eager"} className={`bg-glass/40 object-cover ${className}`} />;
}
