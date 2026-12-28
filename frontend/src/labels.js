// Malzeme adlarının Türkçe karşılıkları (veri setindeki ~960 adın hepsi).
// Backend İngilizce adla çalışır (tanıma + eşleştirme bozulmasın diye);
// arayüz burada adı Türkçe gösterir, karşılığı yoksa olduğu gibi bırakır.
import DATA from "./malzemeler_tr.json";

const NAMES = DATA.ad; // veritabanındaki adlar
const TR = { ...DATA.etiket, ...NAMES };

export const tr = (name) => TR[name] || name;

// Arama kutusu için: Türkçe yazılınca İngilizce adı bulur ("domat" -> "tomato").
const fold = (s) => s.toLocaleLowerCase("tr").normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/ı/g, "i");
// Önce adı yazılanla başlayanlar, sonra içinde geçenler gelir.
export const searchTr = (q) => {
  const f = fold(q.trim());
  if (!f) return [];
  const hits = Object.keys(NAMES).filter((k) => fold(NAMES[k]).includes(f));
  const starts = (k) => (fold(NAMES[k]).startsWith(f) ? 0 : 1);
  return hits.sort((a, b) => starts(a) - starts(b) || NAMES[a].length - NAMES[b].length);
};

// Tarifteki miktarlar ("2 tbs", "1 cup chopped") Türkçe ölçülere çevrilir.
const PHRASES = [
  [/\bto taste\b/gi, "damak tadına göre"], [/\bto serve\b/gi, "servis için"],
  [/\bfor frying\b/gi, "kızartmak için"], [/\bto glaze\b/gi, "üzerine sürmek için"],
  [/\bas required\b/gi, "gerektiği kadar"], [/\bfree[- ]range\b/gi, "köy"],
  [/\bfl\.? ?oz\b/gi, "ons (sıvı)"], [/\bsoaked overnight\b/gi, "bir gece ıslatılmış"],
];
const WORDS = {
  tsp: "çay kaşığı", teaspoon: "çay kaşığı", teaspoons: "çay kaşığı",
  tbs: "yemek kaşığı", tbsp: "yemek kaşığı", tblsp: "yemek kaşığı", tbls: "yemek kaşığı",
  tablespoon: "yemek kaşığı", tablespoons: "yemek kaşığı",
  cup: "su bardağı", cups: "su bardağı", lb: "libre", lbs: "libre", pound: "libre", pounds: "libre",
  oz: "ons", ounce: "ons", ounces: "ons", grams: "g", litre: "litre", litres: "litre", quart: "litre", quarts: "litre",
  milliliters: "ml", inch: "inç", pinch: "tutam", pinches: "tutam", handful: "avuç", handfull: "avuç", handfuls: "avuç",
  dash: "birkaç damla", splash: "biraz", drizzle: "gezdirmelik", sprinkling: "serpmelik", sprinking: "serpmelik",
  spinkling: "serpmelik", knob: "parça", bunch: "demet", sprig: "dal", sprigs: "dal", garnish: "süslemek için",
  topping: "üzeri için", dusting: "serpmek için", brushing: "sürmek için",
  chopped: "doğranmış", sliced: "dilimlenmiş", diced: "küp doğranmış", minced: "kıyılmış", crushed: "ezilmiş",
  grated: "rendelenmiş", peeled: "soyulmuş", beaten: "çırpılmış", shredded: "rendelenmiş", mashed: "ezilmiş",
  halved: "ikiye bölünmüş", skinned: "derisi alınmış", boneless: "kemiksiz", steamed: "buharda pişmiş",
  boiled: "haşlanmış", seperated: "ayrılmış", separated: "ayrılmış", cut: "kesilmiş", into: "", strips: "şerit",
  finely: "ince", thinly: "ince", roughly: "iri", thin: "ince", thick: "kalın", fresh: "taze", dried: "kuru",
  large: "büyük", medium: "orta", small: "küçük", sized: "boy", whole: "bütün", half: "yarım", one: "bir",
  clove: "diş", cloves: "diş", slice: "dilim", slices: "dilim", piece: "adet", pieces: "adet", leaves: "yaprak",
  leaf: "yaprak", head: "baş", heads: "baş", bulb: "baş", stalk: "sap", stalks: "sap", stick: "çubuk", sticks: "çubuk",
  pod: "kabuk", pods: "kabuk", cubes: "küp", chunks: "parça", wedges: "dilim", drops: "damla", shot: "shot", shots: "shot",
  can: "kutu", cans: "kutu", tin: "kutu", tins: "kutu", jar: "kavanoz", packet: "paket", pack: "paket", bag: "poşet",
  bottle: "şişe", pot: "kase", tubs: "kutu", part: "ölçü", parts: "ölçü", juice: "suyu", zest: "kabuğu rendesi",
  ground: "öğütülmüş", hot: "sıcak", boiling: "kaynar", raw: "çiğ", top: "üzeri", of: "", and: "ve", the: "", with: "ile",
};
export const trMeasure = (m) => {
  let s = m || "";
  for (const [re, t] of PHRASES) s = s.replace(re, t);
  s = s.replace(/[A-Za-z]+/g, (w) => (w.toLowerCase() in WORDS ? WORDS[w.toLowerCase()] : w));
  return s.replace(/\s+/g, " ").trim();
};
