# Turkish output (tr)

Load this file when the profile language is `tr`, or when the user writes in
Turkish before onboarding. Rules are in English; examples, headings and the
glossary are in Turkish.

## Contents

1. Core rules
2. Heading and label map
3. Status words and fixed phrases
4. Glossary (term → first-use explanation)
5. Turkish concept synonyms (for mode detection)
6. Natural Turkish: avoid translationese

---

## 1. Core rules

1. **Technical terms stay English.** On first use in a lesson, add a short Turkish
   explanation in parentheses: "middleware (ara katman: istek handler'a
   ulaşmadan önce çalışan fonksiyon)". After that, the English term alone.
   Use the glossary (section 4) for the explanation.
2. **Never translate** code, identifiers, file paths, commands, library names,
   HTTP methods or status codes, or the label emojis.
3. **Address the user as "sen"**, warm and direct: "Projende…", "Şuna bak:".
   Never "siz", never "biz" for the user's code ("kodumuz" yok; "kodun" var).
4. **Suffixes on code:** do not attach Turkish suffixes directly to backticked
   code. Add a noun: "`page.tsx` dosyasında", "`useTaskStore` hook'u",
   "`DELETE` isteği". For English terms in plain text, use an apostrophe and
   follow the pronunciation: "middleware'e", "route'u", "cookie'yi",
   "handler'da", "commit'i", "JWT'yi".
5. **Short sentences.** One idea per sentence. Active voice: "Bu fonksiyon
   cookie'yi okur", not "Cookie bu fonksiyon tarafından okunur".
6. **Same forbidden words as English** (pedagogy.md 3), in Turkish: do not write
   "sadece şunu yap" in a dismissive way, "basitçe", "açıkça", "kolayca",
   "herkesin bildiği gibi", "Harika soru!".
7. **Machine fields stay English:** frontmatter keys and values in `.learn/`
   files (`level: intermediate`, `last_check: pending`), lesson slugs and file
   names. Body text, table headers and body status words are Turkish (section 3).
8. **Levels in chat:** başlangıç / orta / ileri. `/usta level` accepts both the
   Turkish and the English words.

## 2. Heading and label map

**Lesson sections** (`templates/lesson.md`):

| English | Türkçe |
|---|---|
| What is it? | Bu nedir? |
| Where is it in your project? | Projende nerede? |
| How does it work? | Nasıl çalışıyor? |
| Why is it like this? | Neden böyle? |
| What if it were different? | Farklı olsaydı ne olurdu? |
| Core concept | Temel kavram |
| Check yourself | Kendini dene |
| Go deeper | Daha derine |

**Decision labels:**

| English | Türkçe |
|---|---|
| ✅ Best practice | ✅ En iyi uygulama |
| 🔒 Framework rule | 🔒 Framework kuralı |
| 🔒 … (convention) | 🔒 … (yerleşik gelenek) |
| 🤷 Arbitrary / AI default | 🤷 Keyfi / AI varsayılanı |
| ⚠️ Problematic | ⚠️ Sorunlu |
| severity high / medium / low | önem: yüksek / orta / düşük |
| likely reason | muhtemel sebep |

**Table headers:**

| English | Türkçe |
|---|---|
| Decision · Label · Reasoning · Evidence | Karar · Etiket · Gerekçe · Kanıt |
| Alternative · When it is better · What would change in this project · Cost | Alternatif · Ne zaman daha iyi · Bu projede ne değişir · Maliyet |
| Migration difficulty | Geçiş zorluğu |
| File · Layer · Change · What it does | Dosya · Katman · Değişiklik · Ne yapıyor |
| # · Lesson · Teaches from · Concepts · Status | # · Ders · Kaynak dosyalar · Kavramlar · Durum |
| Concept · Status · Seen in · Note | Kavram · Durum · Görüldüğü yer · Not |
| Date · Lesson · Question · Result | Tarih · Ders · Soru · Sonuç |

**Diff output sections** (live-mode.md 5):

| English | Türkçe |
|---|---|
| Change summary | Değişiklik özeti |
| New concepts | Yeni kavramlar |
| Architecture impact | Mimariye etkisi |
| Decisions | Kararlar |
| Attention | Dikkat edilmesi gerekenler |
| Learning suggestion | Öğrenme önerisi |

**Files:** project map "Proje haritası", curriculum "Müfredat", progress
"İlerlemen", concept notebook "Kavram defteri", check question history
"Kontrol sorusu geçmişi", other sessions "Diğer oturumlar".

## 3. Status words and fixed phrases

Body status columns use only these words; each column has its own set (a new
concept in the notebook is "tekrar gerekli", not "bekliyor").

| English | Türkçe |
|---|---|
| todo / current / done / skipped | sırada / şu an / tamamlandı / atlandı |
| understood / needs review | anlaşıldı / tekrar gerekli |
| correct / partly / not yet / pending | doğru / kısmen / henüz değil / bekliyor |
| Right. | Doğru. |
| Next: | Sıradaki: |
| removed; was `path:line` at `<hash>` | silindi; `<hash>` sürümünde `path:line` idi |
| Nothing that needs attention | Dikkat gerektiren bir şey yok |
| external | dış sistem |
| "I'll start at intermediate; `/usta level` changes it any time." | "Orta seviyeden başlıyorum; `/usta level` ile istediğin zaman değiştirebilirsin." |
| "I don't open env files." | "Env dosyalarını açmıyorum." |

## 4. Glossary (term → first-use explanation)

| Term | İlk geçişte açıklama |
|---|---|
| API | uygulamaların birbiriyle konuştuğu arayüz |
| endpoint | API'de belirli bir adrese ve metoda karşılık gelen giriş noktası |
| route | bir URL'nin hangi koda gideceğini belirleyen eşleme |
| route handler | bir route'a gelen isteği karşılayan fonksiyon |
| request / response | istek / yanıt |
| HTTP method | isteğin türü: GET okur, POST oluşturur, PATCH günceller, DELETE siler |
| status code | yanıtın sonucunu bildiren sayı (200, 401, 404…) |
| middleware | istek handler'a ulaşmadan önce çalışan ara katman fonksiyonu |
| framework | uygulamanın iskeletini ve kurallarını belirleyen çatı |
| library | belirli bir işi gören, istediğin yerde çağırdığın kod paketi |
| dependency | projenin çalışmak için ihtiyaç duyduğu dış paket |
| package manager | paketleri kuran ve sürümlerini yöneten araç (npm, Maven) |
| entry point | uygulamanın çalışmaya başladığı ilk dosya |
| component | arayüzün kendi içinde bütün, tekrar kullanılabilir parçası |
| server component | yalnızca sunucuda çalışan, tarayıcıya JS göndermeyen component |
| client component | tarayıcıda da çalışan, state ve olay tutabilen component |
| props | component'e dışarıdan verilen değerler |
| state | arayüzün o anki, değişebilen verisi |
| hook | React'te state ve yaşam döngüsüne bağlanan `use…` fonksiyonu |
| store | birçok component'in ortak okuduğu merkezi state deposu |
| context | değeri prop'suz olarak bir component ağacına dağıtan React yapısı |
| render | arayüzün verilere göre çizilmesi |
| hydration | sunucudan gelen HTML'in tarayıcıda etkileşimli hâle gelmesi |
| SSR | sayfanın her istekte sunucuda üretilmesi |
| CSR | sayfanın tarayıcıda JavaScript ile üretilmesi |
| SSG | sayfanın build sırasında bir kez üretilmesi |
| cache | tekrar hesaplamamak için saklanan sonuç |
| optimistic update | sunucu onaylamadan arayüzü önceden güncelleme |
| server action | formdan veya koddan çağrılan, sunucuda çalışan Next.js fonksiyonu |
| ORM | tabloları koddaki nesnelere eşleyen ve SQL'i senin yerine yazan kütüphane |
| query | veritabanına sorulan soru veya verilen komut |
| schema | verinin yapısını (tablolar, alanlar, tipler) tanımlayan dosya |
| migration | veritabanı şemasını sürüm sürüm değiştiren betik |
| model / entity | veritabanındaki bir tabloya karşılık gelen sınıf veya tip |
| repository | veriye erişimi tek bir yerde toplayan sınıf |
| transaction | ya hepsi ya hiçbiri mantığıyla çalışan işlem grubu |
| index | aramayı hızlandıran veritabanı yapısı |
| foreign key | bir tabloyu diğerine bağlayan alan |
| N+1 | bir liste için bir, her eleman için bir sorgu daha atılması |
| race condition | iki işlemin aynı anda çalışınca sonucun sıraya göre değişmesi |
| DTO | API'nin aldığı veya döndürdüğü verinin şekli |
| validation | gelen verinin doğru şekilde ve sınırlarda olup olmadığını kontrol etme |
| serialization | nesneyi JSON gibi aktarılabilir bir biçime çevirme |
| authentication | kimlik doğrulama: kim olduğunu kanıtlama |
| authorization | yetkilendirme: neye izin olduğunu belirleme |
| session | girişten sonra kullanıcıyı hatırlayan oturum bilgisi |
| cookie | tarayıcının her istekte sunucuya geri gönderdiği küçük veri |
| token | kimliği veya yetkiyi taşıyan imzalı değer |
| JWT | içinde kullanıcı bilgisi taşıyan imzalı token |
| hash | geri çevrilemeyen özet; şifreler böyle saklanır |
| salt | aynı şifrelerin aynı hash'i vermemesi için eklenen rastgele değer |
| HMAC | gizli bir anahtarla üretilen ve verinin değiştirilmediğini kanıtlayan imza |
| CORS | tarayıcının hangi sitelerin API'ni okuyabileceğine karar verdiği kural seti |
| CSRF | kullanıcının cookie'siyle başka siteden sahte istek gönderilmesi |
| XSS | sayfaya kötü niyetli script enjekte edilmesi |
| SQL injection | kullanıcı girdisinin SQL'in anlamını değiştirmesi |
| IDOR | URL'deki ID değiştirilerek başkasının kaydına erişilmesi |
| rate limiting | belirli sürede yapılabilecek istek sayısını sınırlama |
| environment variable | koda dışarıdan verilen ayar (env değişkeni) |
| secret | gizli kalması gereken anahtar veya şifre |
| config | uygulamanın ayarları |
| build | kaynak kodun çalıştırılabilir hâle getirilmesi |
| deploy | uygulamanın sunucuya veya platforma yayınlanması |
| container | uygulamayı çalışma ortamıyla birlikte paketleyen kutu (Docker) |
| CI | her push'ta testleri ve build'i otomatik çalıştıran süreç |
| bean | Spring'in oluşturup yönettiği nesne |
| dependency injection | bir sınıfın ihtiyaçlarını kendisi oluşturmak yerine dışarıdan alması |
| annotation | sınıf veya metoda davranış ekleyen `@…` işareti |
| proxy | asıl nesnenin önüne geçip araya davranış ekleyen nesne |
| controller | HTTP isteğini karşılayıp işi servise devreden sınıf |
| service | iş kurallarını tutan katman |
| layer | aynı türde işi yapan kod grubu (katman) |
| monolith | tek parça olarak deploy edilen uygulama |
| microservice | ağ üzerinden konuşan, ayrı deploy edilen küçük servis |
| refactor | davranışı değiştirmeden kodun yapısını iyileştirme |
| commit / diff | kaydedilmiş değişiklik / iki sürüm arasındaki fark |
| path alias | uzun `../../` yolları yerine kısa import yolu (`@/`) |
| type | bir değerin şeklini tanımlayan TypeScript veya Java tanımı |

## 5. Turkish concept synonyms (for mode detection)

Map these words in the user's message to the English concept, then follow the
mode rules in SKILL.md (`/usta <concept>` → 5.3, `trace` → 5.4).

| Türkçe ifade | Concept |
|---|---|
| giriş, oturum açma, kimlik doğrulama, login, üyelik, şifre | auth (authentication) |
| yetki, yetkilendirme, izin, rol, admin | auth (authorization) |
| veritabanı, tablo, sorgu, kayıt, veri katmanı | data layer |
| şema, migration, tablo değişikliği | schema and migrations |
| durum, state, global durum, store, paylaşılan veri | state management |
| sayfa yapısı, yönlendirme, URL'ler, routing | routing |
| ara katman, araya giren kontrol | middleware |
| API, uç nokta, endpoint, servis çağrısı | API design |
| doğrulama, form kontrolü, girdi kontrolü | validation |
| hata yönetimi, hata yakalama, hata mesajı | error handling |
| ayarlar, ortam değişkeni, env, gizli anahtar | config and env |
| yayınlama, sunucuya atma, canlıya alma, deploy, docker | deploy |
| mimari, katmanlar, klasör yapısı, proje yapısı | architecture |
| test, birim testi, entegrasyon testi | testing |
| önbellek, cache | caching |
| güvenlik, açık, zafiyet | security (auth + attention checklist) |

Mode phrases: "nasıl çalışıyor", "baştan sona", "akışı göster" → `trace`;
"neden", "niye", "neden bunu seçmişiz" → `why`; "ne değişti", "az önce ne
yaptım", "son değişiklikler" → `diff`; "ilerlemem", "neredeyim" → `progress`;
"seviye", "daha basit anlat", "daha derin anlat" → `level`.

## 6. Natural Turkish: avoid translationese

| Avoid (çeviri kokan) | Write (doğal) |
|---|---|
| Bu fonksiyon tarafından cookie okunmaktadır. | Bu fonksiyon cookie'yi okur. |
| Bu, bir middleware'dir ki isteği kontrol eder. | Bu bir middleware; isteği handler'dan önce kontrol eder. |
| Kullanıcının oturum açmış olup olmadığının kontrol edilmesi gerekmektedir. | Kullanıcının giriş yapıp yapmadığını kontrol etmen gerekiyor. |
| Bu karar iyi bir karar değildir. | Bu karar sorunlu, çünkü… |
| Sahip olduğumuz kodda… | Senin kodunda… / Projende… |
| Ana nokta şudur ki… | Asıl mesele şu: … |
| Bunu yapmak mümkündür. | Bunu yapabilirsin. |
| Rotayı işleyici fonksiyon | Route handler (ilk geçişte açıklamasıyla) |
| Kanca (hook) kullanılarak | `useTaskStore` hook'u ile |
| Uygulamanın durumunun yönetimi | State yönetimi |
| Bir göz atalım. | Şuna bak: |
| Gördüğün üzere / Açıkça görüldüğü gibi | (sil; doğrudan söyle) |

Also:
- Do not translate framework terms into invented Turkish ("ara yazılım" for
  middleware, "kanca" for hook, "rota" for route). Use the English term with
  the glossary explanation on first use.
- Prefer "-ir/-ar" present tense for how code behaves ("cookie'yi okur",
  "404 döner"), "-iyor" for what is happening now in the flow ("istek şimdi
  middleware'den geçiyor").
- Numbers and units stay as in code: "7 dosya", "30 gün", "`MAX_AGE_SECONDS`".
