// Malzemelerin Türkçe adları ve resimleri. Backend İngilizce ad kullanır (eşleştirme için);
// arayüz karşılığı olanları Türkçe gösterir, olmayanları olduğu gibi bırakır.
// Resmi olmayan malzeme rafta kavanozla gösterilir.
export const GROUPS = [
  { title: "Süt ve yumurta", items: {
    egg: ["yumurta", "🥚"], milk: ["süt", "🥛"], butter: ["tereyağı", "🧈"], cheese: ["peynir", "🧀"],
    feta: ["beyaz peynir", "🧀"], parmesan: ["parmesan", "🧀"], mozzarella: ["mozzarella", "🧀"],
    "cream cheese": ["krem peynir"], yogurt: ["yoğurt"], cream: ["krema"], "sour cream": ["ekşi krema"],
  } },
  { title: "Sebze", items: {
    tomato: ["domates", "🍅"], onion: ["soğan", "🧅"], "green onion": ["yeşil soğan", "🌱"], garlic: ["sarımsak", "🧄"],
    potato: ["patates", "🥔"], "sweet potato": ["tatlı patates", "🍠"], carrot: ["havuç", "🥕"],
    "bell pepper": ["dolmalık biber", "🫑"], "chili pepper": ["acı biber", "🌶️"], cucumber: ["salatalık", "🥒"],
    lettuce: ["marul / yeşillik", "🥬"], spinach: ["ıspanak", "🥬"], kale: ["kara lahana", "🥬"],
    broccoli: ["brokoli", "🥦"], cauliflower: ["karnabahar", "🥦"], cabbage: ["lahana", "🥬"], zucchini: ["kabak", "🥒"],
    eggplant: ["patlıcan", "🍆"], mushroom: ["mantar", "🍄"], corn: ["mısır", "🌽"], peas: ["bezelye", "🫛"],
    "green beans": ["taze fasulye", "🫛"], celery: ["kereviz sapı", "🌿"], leek: ["pırasa", "🌱"], beetroot: ["pancar"],
    radish: ["turp"], pumpkin: ["bal kabağı", "🎃"], olives: ["zeytin", "🫒"],
  } },
  { title: "Et, tavuk, balık", items: {
    chicken: ["tavuk", "🍗"], beef: ["dana eti", "🥩"], "minced meat": ["kıyma", "🥩"], lamb: ["kuzu eti", "🍖"],
    pork: ["domuz eti", "🥩"], sausage: ["sosis / sucuk", "🌭"], bacon: ["pastırma / bacon", "🥓"], ham: ["jambon", "🥓"],
    fish: ["balık", "🐟"], salmon: ["somon", "🐟"], tuna: ["ton balığı", "🐟"], shrimp: ["karides", "🦐"],
  } },
  { title: "Meyve", items: {
    lemon: ["limon", "🍋"], lime: ["misket limonu", "🍋‍🟩"], apple: ["elma", "🍎"], banana: ["muz", "🍌"],
    orange: ["portakal", "🍊"], avocado: ["avokado", "🥑"], strawberry: ["çilek", "🍓"],
  } },
  { title: "Kiler", items: {
    rice: ["pirinç", "🍚"], pasta: ["makarna", "🍝"], noodles: ["erişte / noodle", "🍜"], bread: ["ekmek", "🍞"],
    flour: ["un"], lentils: ["mercimek"], chickpeas: ["nohut"], beans: ["kuru fasulye", "🫘"],
    "tomato paste": ["salça", "🥫"], "olive oil": ["zeytinyağı"], sugar: ["şeker"], honey: ["bal", "🍯"],
    "coconut milk": ["hindistan cevizi sütü", "🥥"], "soy sauce": ["soya sosu"],
  } },
  { title: "Taze otlar", items: {
    parsley: ["maydanoz", "🌿"], dill: ["dereotu", "🌿"], mint: ["nane", "🌿"], coriander: ["kişniş", "🌿"],
    basil: ["fesleğen", "🌿"], ginger: ["zencefil", "🫚"],
  } },
];

// Seçim listesinde olmayan ama tariflerde geçenler (arama kutusu ve "eksik" satırları için).
const EXTRA = {
  salt: "tuz", "black pepper": "karabiber", water: "su", oil: "yağ", "vegetable oil": "sıvı yağ",
  // Baharat
  paprika: "toz kırmızı biber", thyme: "kekik", cinnamon: "tarçın", "bay leaf": "defne yaprağı", cumin: "kimyon",
  allspice: "yenibahar", nutmeg: "muskat", cardamom: "kakule", "cayenne pepper": "acı toz biber", turmeric: "zerdeçal",
  rosemary: "biberiye", chives: "frenk soğanı", cloves: "karanfil", oregano: "yabani mercanköşk (oregano)", saffron: "safran",
  "curry powder": "köri", "chili powder": "acı toz biber (chili)", "garlic powder": "sarımsak tozu", "garam masala": "garam masala",
  "red pepper flakes": "pul biber", "harissa spice": "harissa baharatı", "ground coriander": "toz kişniş",
  "coriander seeds": "kişniş tohumu", marjoram: "mercanköşk", "star anise": "yıldız anason", "fennel seeds": "rezene tohumu",
  "caraway seed": "frenk kimyonu", "celery salt": "kereviz tuzu", "onion salt": "soğan tuzu", sage: "adaçayı",
  "sichuan pepper": "siçuan biberi", peppercorns: "tane karabiber", "summer savoury": "zahter", "mustard powder": "toz hardal",
  "chinese five spice powder": "beş baharat karışımı", "all-purpose seasoning": "baharat karışımı", seasoning: "baharat",
  "poppy seeds": "haşhaş tohumu", "sesame seed": "susam", "jamaican curry powder": "jamaika körisi",
  // Fırın ve tatlı
  "baking powder": "kabartma tozu", "vanilla extract": "vanilya", "vanilla pod": "vanilya çubuğu", "vanilla sugar": "vanilyalı şeker",
  cornstarch: "mısır nişastası", "potato starch": "patates nişastası", starch: "nişasta", "icing sugar": "pudra şekeri",
  yeast: "maya", breadcrumbs: "galeta unu", "bicarbonate of soda": "karbonat", "condensed milk": "yoğunlaştırılmış süt",
  "sweetened condensed milk": "şekerli yoğunlaştırılmış süt", "evaporated milk": "buharlaştırılmış süt", "dark chocolate": "bitter çikolata",
  "milk chocolate": "sütlü çikolata", "plain chocolate": "bitter çikolata", "chocolate chips": "damla çikolata",
  "white chocolate chips": "beyaz damla çikolata", "cocoa powder": "kakao", cocoa: "kakao", "unsweetened cocoa": "şekersiz kakao", cacao: "kakao",
  "puff pastry": "milföy hamuru", "shortcrust pastry": "tart hamuru", "filo pastry": "yufka", shortening: "katı yağ", lard: "domuz yağı",
  suet: "iç yağı", ghee: "sade yağ", "almond extract": "badem özütü", "almond essence": "badem esansı", custard: "muhallebi (custard)",
  "digestive biscuits": "yulaflı bisküvi", "golden syrup": "şeker şurubu", "black treacle": "koyu pekmez (melas)", molasses: "melas",
  "maple syrup": "akçaağaç şurubu", "palm sugar": "palmiye şekeri", "coco sugar": "hindistan cevizi şekeri", "ground sugar": "toz şeker",
  semolina: "irmik", cornmeal: "mısır unu", "rice flour": "pirinç unu", "rye flour": "çavdar unu", tapioca: "tapyoka",
  "gelatine leafs": "yaprak jelatin", marzipan: "badem ezmesi", "meringue nests": "beze", "miniature marshmallows": "mini marshmallow",
  "ice cream": "dondurma", "dulce de leche": "süt reçeli", "candied peel": "şekerlenmiş kabuk", "mixed peel": "şekerlenmiş kabuk",
  "glace cherry": "kiraz şekerlemesi", "raspberry jam": "ahududu reçeli", "apricot jam": "kayısı reçeli", jam: "reçel",
  "orange blossom water": "portakal çiçeği suyu", "rose water": "gül suyu", "egg wash": "üzerine sürmek için yumurta",
  // Kuruyemiş ve kuru meyve
  almonds: "badem", peanuts: "yer fıstığı", "roasted peanut": "kavrulmuş yer fıstığı", walnuts: "ceviz", "pine nuts": "çam fıstığı",
  pistachio: "antep fıstığı", "pecan nuts": "pikan cevizi", "cashew nuts": "kaju", raisins: "kuru üzüm", currants: "kuş üzümü",
  "dried apricots": "kuru kayısı", "dried fruit": "kuru meyve", "dried cranberries": "kuru kızılcık", prunes: "kuru erik", coconut: "hindistan cevizi",
  "peanut butter": "fıstık ezmesi", tahini: "tahin", figs: "incir", "fruit mix": "meyve karışımı",
  // Sos, sirke, su
  "chicken stock": "tavuk suyu", "beef stock": "et suyu", "vegetable stock": "sebze suyu", "fish stock": "balık suyu", "lamb stock": "kuzu suyu",
  "fish sauce": "balık sosu", "oyster sauce": "istiridye sosu", "worcestershire sauce": "worcestershire sosu", hotsauce: "acı sos",
  "chilli sauce": "acı biber sosu", "sweet chilli sauce": "tatlı acı sos", "garlic sauce": "sarımsaklı sos", "barbeque sauce": "barbekü sosu",
  "duck sauce": "ördek sosu", "chimichurri sauce": "chimichurri sosu", "tomato ketchup": "ketçap", "tomato sauce": "domates sosu", passata: "domates püresi",
  mayonnaise: "mayonez", mustard: "hardal", "dijon mustard": "dijon hardalı", "english mustard": "ingiliz hardalı", horseradish: "yaban turpu",
  vinegar: "sirke", "red wine vinegar": "kırmızı üzüm sirkesi", "white wine vinegar": "beyaz üzüm sirkesi", "white vinegar": "beyaz sirke",
  "rice vinegar": "pirinç sirkesi", "apple cider vinegar": "elma sirkesi", "cider vinegar": "elma sirkesi", "sherry vinegar": "şeri sirkesi",
  "balsamic vinegar": "balzamik sirke", "sesame seed oil": "susam yağı", "coconut oil": "hindistan cevizi yağı", "coconut cream": "hindistan cevizi kreması",
  "tamarind paste": "demirhindi ezmesi", "red pepper paste": "biber salçası", "ginger paste": "zencefil ezmesi",
  "ginger garlic paste": "zencefil sarımsak ezmesi", "thai red curry paste": "kırmızı köri ezmesi", "red curry paste": "kırmızı köri ezmesi",
  "thai green curry paste": "yeşil köri ezmesi", hummus: "humus", "pickle juice": "turşu suyu", "dill pickles": "salatalık turşusu",
  sauerkraut: "lahana turşusu", capers: "kapari", "orange juice": "portakal suyu", mirin: "mirin", sake: "sake",
  "white wine": "beyaz şarap", "dry white wine": "sek beyaz şarap", "red wine": "kırmızı şarap", "cooking wine": "yemeklik şarap",
  brandy: "brendi", "dry sherry": "sek şeri", sherry: "şeri", beer: "bira", "dark beer": "siyah bira", "dark rum": "koyu rom",
  // Et ve deniz ürünü
  squid: "kalamar", clams: "deniz tarağı", mussels: "midye", "salt cod": "tuzlu morina", "smoked haddock": "tütsülenmiş mezgit",
  "anchovy fillet": "ançüez", sardines: "sardalya", "dried shrimp": "kurutulmuş karides", "frozen seafood mix": "dondurulmuş deniz ürünü karışımı",
  "lamb loin chops": "kuzu pirzola", "lamb kidney": "kuzu böbreği", "beef shin": "dana incik", "flank steak": "dana böğür eti", oxtail: "öküz kuyruğu",
  "corned beef": "konserve sığır eti", "goat meat": "keçi eti", "duck legs": "ördek budu", "goose fat": "kaz yağı", "chicken liver": "tavuk ciğeri",
  "black pudding": "kan sosisi", "pork tenderloin": "domuz bonfile", "pork back ribs": "domuz kaburga", "pork belly slices": "domuz göbek dilimleri",
  "jamón ibérico": "ispanyol jambonu", "italian fennel sausages": "rezeneli italyan sosisi",
  // Peynir ve süt
  mascarpone: "mascarpone", ricotta: "lor (ricotta)", "goats cheese": "keçi peyniri", brie: "brie peyniri", "gouda cheese": "gouda peyniri",
  "swiss cheese": "isviçre peyniri", pecorino: "pecorino peyniri", "shredded mexican cheese": "rendelenmiş meksika peyniri", "clotted cream": "kaymak",
  // Sebze, meyve, bakliyat, tahıl
  "bean sprouts": "fasulye filizi", fennel: "rezene", "fennel bulb": "rezene", asparagus: "kuşkonmaz", "broad beans": "bakla", celeriac: "kereviz",
  turnips: "şalgam", swede: "sarı şalgam", "butternut squash": "balkabağı (butternut)", squash: "kabak (squash)", "pak choi": "pak choi (çin lahanası)",
  "napa cabbage": "çin lahanası", "chinese broccoli": "çin brokolisi", "daikon radish": "beyaz turp", "jerusalem artichokes": "yer elması",
  "roasted pepper": "közlenmiş biber", "romano pepper": "kapya biber", "shiitake mushrooms": "şitaki mantarı", "oyster mushrooms": "istiridye mantarı",
  "chestnut mushroom": "kestane mantarı", "bamboo shoot": "bambu filizi", "water chestnut": "su kestanesi", "sugar snap peas": "şeker bezelyesi",
  "stir-fry vegetables": "sote sebze karışımı", plantain: "pişirmelik muz", cassava: "manyok", breadfruit: "ekmek ağacı meyvesi", rhubarb: "ravent",
  "hispi (sweetheart) cabbage": "sivri lahana", "jersey royal potatoes": "taze patates", lemongrass: "limon otu", "lemongrass stalks": "limon otu",
  galangal: "havlıcan", "lime leaves": "misket limonu yaprağı", "makrut lime leaves": "misket limonu yaprağı", "kaffir lime leaves": "misket limonu yaprağı",
  "banana leaves": "muz yaprağı", raspberries: "ahududu", blackberries: "böğürtlen", blueberries: "yaban mersini", mango: "mango", apricot: "kayısı",
  peaches: "şeftali", "pineapple chunks": "ananas", "brown lentils": "yeşil mercimek", "dried white beans": "kuru fasulye", "soya bean": "soya fasulyesi",
  couscous: "kuskus", quinoa: "kinoa", buckwheat: "karabuğday", oats: "yulaf", tofu: "tofu", "rye bread": "çavdar ekmeği", "naan bread": "naan ekmeği",
  "corn tortillas": "mısır tortillası", "sesame seed burger buns": "susamlı hamburger ekmeği", pretzels: "çubuk kraker", "rice paper sheets": "pirinç yufkası",
  "rice stick noodles": "pirinç eriştesi", "brown rice noodle": "esmer pirinç eriştesi", "vermicelli rice noodles": "ince pirinç eriştesi", "udon noodles": "udon eriştesi",
};

const TR = { ...EXTRA };
const EMOJI = {};
for (const { items } of GROUPS) {
  for (const [name, [label, emoji]] of Object.entries(items)) { TR[name] = label; EMOJI[name] = emoji; }
}

export const STAPLES = new Set(["salt", "water", "black pepper", "oil", "vegetable oil"]);
export const TR_NAMES = [...new Set(Object.values(TR))].sort((a, b) => a.localeCompare(b, "tr"));
export const tr = (name) => TR[name] || name;
export const emoji = (name) => EMOJI[name];

// Arama kutusu için: Türkçe yazılınca İngilizce adı bulur ("domat" -> "tomato"). Başı tutanlar önce gelir.
const fold = (s) => s.toLocaleLowerCase("tr").normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/ı/g, "i");
export const searchTr = (q) => {
  const f = fold(q);
  return Object.keys(TR)
    .filter((k) => fold(TR[k]).includes(f))
    .sort((a, b) => fold(TR[b]).startsWith(f) - fold(TR[a]).startsWith(f));
};

// Admin formu: "yumurta" yazılırsa "egg" kaydedilir, yoksa eşleştirme bu malzemeyi tanımaz.
export const fromTr = (text) => Object.keys(TR).find((k) => fold(TR[k]) === fold(text.trim())) || text.trim();
