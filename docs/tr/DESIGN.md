[English](../DESIGN.md) | **Türkçe**

# usta: tasarım

Bu doküman usta'nın nasıl çalıştığını ve neden böyle kurulduğunu anlatıyor.
Skill'in kendisi [`skills/usta/`](../../skills/usta/) klasöründe; giriş noktası
[`SKILL.md`](../../skills/usta/SKILL.md).

## İçindekiler

1. Amaç ve hedef kitle
2. İlkeler
3. Mimari
4. Pipeline
5. Modlar
6. Ders
7. Karar etiketleri
8. Seviyeler
9. Canlı mod
10. usta'nın yazdığı dosyalar
11. Güvenlik
12. Kararlar ve gerekçeleri
13. v1'in kapsamı dışında kalanlar

---

## 1. Amaç ve hedef kitle

usta, vibe coding ile yazılmış bir projeyi, o projenin sahibine yönelik kişisel
bir ders kitabına çevirir. Projeyi tarar, kullanıcının seviyesine göre bir
müfredat çıkarır ve her dersi kullanıcının kendi kodundan, tıklanabilir dosya ve
satır referanslarıyla anlatır.

Anlatım büyükten küçüğe gider: önce klasör yapısı ve mimari, sonra bu yapıların
içindeki kod sistemleri, en son kararların nedenleri, alternatifleri ve başka bir
yapı seçilseydi neyin değişeceği. **Amaç kod yazdırmak değil, anlamak.**

Tasarımın merkezinde biraz kod okuyabilen ama derinleşmek isteyen kullanıcı
(orta seviye) var. Başlangıç ve ileri seviyedeki kullanıcılar aynı ders
şablonunu farklı derinlikte alır.

usta'yı farklı kılan üç şey var ve tasarım bunları korur:

1. **"Ya başka türlü olsaydı" analizi.** Her önemli karar için, alternatif
   seçilseydi **bu projede** somut olarak neyin değişeceği: dosyalar, satırlar,
   davranış, maliyet.
2. **Dürüst karar etiketleri.** ✅ 🔒 🤷 ⚠️; özellikle "bu bilinçli bir seçim
   değil, yaygın bir varsayılan" ayrımı.
3. **Mimari öncelikli, kalıcı müfredat ve gerçek iki dillilik.** Proje haritası,
   trace'ler, ilerleme takibi ve doğal İngilizce ile Türkçe.

## 2. İlkeler

1. **Hep koda bağlı.** Her iddia, oturumda okunmuş bir `path:line`
   referansıyla gelir. Referans verilemeyen şey anlatılmaz.
2. **Büyükten küçüğe.** Mimari → modüller → kod desenleri → kararlar.
3. **Ne, neden ve ya başka türlü olsaydı.** Karşı senaryo zorunlu.
4. **Dürüst etiketler.** Her önemli yapı dört etiketten birini alır.
5. **Salt okunur.** Kullanıcının kaynak koduna asla dokunulmaz. usta yalnızca
   `.learn/` klasörüne ve izin alarak `.gitignore` dosyasına yazar.
6. **Aktif öğrenme.** Her ders bir kontrol sorusuyla ya da küçük, geri
   alınabilir bir görevle biter. Görevi usta değil, kullanıcı yapar.
7. **Uydurma yok.** Belgelenmemiş bir neden "muhtemel sebep" olarak sunulur.
   Dış linkler yalnızca resmî dokümantasyona gider; derin linkten emin
   olunmadığında kök domain verilir.

## 3. Mimari

```
skills/usta/
├── SKILL.md                 modlar, pipeline, kurallar, hangi referansın ne zaman yükleneceği
├── agents/openai.yaml       Codex görünüm bilgileri (ad, kısa açıklama, varsayılan istem)
├── references/              ihtiyaç olunca yüklenir (progressive disclosure)
│   ├── pedagogy.md          ders kuralları, seviyeler, ton, etiketler, kontrol soruları, onboarding
│   ├── analysis-playbook.md keşif, manuel tarama, mimari sinyaller, git geçmişi
│   ├── live-mode.md         /usta diff ayrıntıları
│   ├── decisions-catalog.md alternatifleriyle 30 yaygın karar
│   ├── concepts/            6 dosyada kavram kartları
│   ├── stacks/              react-nextjs, node-express, spring-boot
│   └── i18n/tr-terms.md     Türkçe çıktı kuralları ve sözlük
├── scripts/
│   ├── scan_project.py      projenin JSON özeti
│   └── import_graph.py      dosyadan dosyaya import grafiği (JSON)
└── templates/               ders, proje haritası, müfredat, ilerleme
```

`SKILL.md` 500 satırın altında kalır ve yalnızca her çalıştırmada gereken
bilgiyi taşır. Ayrıntılar `references/` altındadır. Her dosya en fazla 300 satır
civarındadır, başında içindekiler bulunur ve yalnızca bir mod ona ihtiyaç
duyduğunda okunur. Stack rehberlerinden sadece taramayla eşleşen yüklenir.

Script'ler yalnızca Python standart kütüphanesini kullanır (3.8+). Python yoksa
ya da bir script hata verirse usta projeyi Glob, Grep ve Read ile tarar ve bunu
tek kısa satırla belirtir.

**Agent uyumluluğu.** Klasör açık Agent Skills biçimini izler ve hem Claude
Code'da hem OpenAI Codex'te çalışır. Codex frontmatter'dan yalnızca `name` ve
`description` alanlarını okur, gerisini yok sayar. `SKILL.md` dosyasının 0.
bölümü farkları kapatır: komut öneki (`/usta` ya da `$usta`), araç adları,
bulunmayabilecek soru sorma aracı ve Codex'in yerine koymadığı argümanlar ile
skill klasörünün yolu. Codex bir skill'i tek bir mesaj için uygular; bu yüzden
cevap bekleyen her mesaj "Reply with `$usta <your answer>`" satırıyla biter
(kullanıcıya kendi dilinde yazılır) ve usta'nın kendi sorusuna gelen cevap her
moddan önce ele alınır.

## 4. Pipeline

```
[A] Keşif ──▶ [B] Müfredat ──▶ [C] Ders ──▶ [D] Pekiştirme ──▶ [E] İlerleme
     └──▶ .learn/project-map.md (önbellek)              .learn/progress.md
```

- **A. Keşif.** `scan_project.py` stack'i, entry point'leri, ağacı, dikkat çeken
  ve config dosyalarını, test klasörlerini ve boyutu çıkarır. Mimari dersleri ve
  trace'ler için `import_graph.py` de çalışır: proje içi bağlantılar, dış
  paketler, merkez dosyalar. Ardından README, config dosyaları ve `git log`
  okunur; kararların gerçek nedeni çoğu zaman commit mesajlarındadır. Sonuç HEAD
  commit'iyle birlikte `.learn/project-map.md` dosyasında önbelleğe alınır ve
  yalnızca değişen kısımlar yenilenir.
- **B. Müfredat.** Varsayılan bir iskeletten (genel bakış, yapı, bir isteğin
  yolculuğu, veri katmanı, state, auth, config ve deploy, riskler) 6-10 ders
  çıkar. Yalnızca projede gerçekten olan konular kalır, projeye özgü dersler
  eklenir.
- **C. Ders.** Her derste tek fikir, şablona göre (bölüm 6).
- **D. Pekiştirme.** Bir kontrol sorusu. Cevap, ipucu basamaklarıyla
  değerlendirilir: önce ipucu, sonra koddan cevap.
- **E. İlerleme.** Seviye, müfredat durumu, kavram defteri, cevap geçmişi, seri
  sayaçları ve son dersin commit'i.

## 5. Modlar

| Komut | Ne yapar |
|---|---|
| `/usta` | İlk çalıştırma: onboarding, `.gitignore` izni, müfredat, ders 01. Sonrakiler: sıradaki ders. |
| `/usta <path>` | Bir klasörü ya da dosyayı anlatır: rolü, onu kimin import ettiği, neyi import ettiği. |
| `/usta <kavram>` | Bir kavramı bu projenin kodu üzerinden anlatır; proje onu kullanmıyorsa bunu açıkça söyler ve nereye oturacağını gösterir. |
| `/usta trace <özellik>` | Bir özelliği baştan sona izler: tetikleyici → client → ağ → sunucu → guard'lar → validation → mantık → veri → yanıt → arayüz. |
| `/usta why <karar>` | Tek bir kararı inceler: kanıt, etiket, bu projedeki maliyetleriyle alternatifler, bir hüküm. |
| `/usta diff [last <n> \| since-lesson]` | Son değişiklikleri açıklar (bölüm 9). |
| `/usta progress` | İlerlemeyi gösterir; hiçbir şey yazmaz. |
| `/usta level <seviye>` | Seviyeyi değiştirir (`beginner`, `intermediate`, `advanced` ya da Türkçe karşılıkları: `başlangıç`, `orta`, `ileri`). |

Serbest metin en yakın moda eşlenir ("login nasıl çalışıyor" → trace, "neden
Prisma" → why). Müfredat dışındaki dersler 50'den başlayarak numaralanır.

## 6. Ders

| Bölüm | İçerik |
|---|---|
| Bu nedir? | 2-3 cümle: o şey ne ve bu projede ne işe yarıyor |
| Projende nerede? | Doğrulanmış 2-6 `path:line` linki, en büyük birimden başlayarak |
| Nasıl çalışıyor? | Birebir alınmış tek bir kod parçası (en fazla ~20 satır), satır numarasıyla açıklanır |
| Neden böyle? | En az bir etiketli karar; kanıtla ya da "muhtemel sebep" olarak |
| Farklı olsaydı ne olurdu? | En az iki alternatif; her biri burada değişecek dosyaları ve davranışı söyler |
| Temel kavram | Başlangıç seviyesi için: bir benzetme ve ön koşul olan tek fikir |
| Kendini dene | Koddan cevaplanabilen tek bir soru ya da küçük bir görev |
| Daha derine | 1-3 resmî doküman linki |

Ders sohbette gösterilir ve `.learn/lessons/NN-slug.md` dosyasına kaydedilir.
Linkler bu klasöre göre yazıldığı için editörde doğrudan açılır.

## 7. Karar etiketleri

| Etiket | Anlamı |
|---|---|
| ✅ En iyi uygulama | Bu bağlamda doğru ve yerleşik seçim |
| 🔒 Framework kuralı | Tercih değil: framework bunu zorunlu kılıyor (ya da herkesin uyduğu bir gelenek) |
| 🤷 Keyfi / AI varsayılanı | Çalışır, ama eşit derecede geçerli alternatifler var; bilinçli bir seçim izi yok |
| ⚠️ Sorunlu | Güvenlik açığı, doğruluk hatası, ölçeklenmeyen yapı ya da bilinen bir anti-pattern |

Etiket sabit bir sırayla seçilir ve ilk "evet"te durulur: ⚠️ → 🔒 → ✅ → 🤷. Her
⚠️ tek cümlelik bir etki ve bir önem derecesiyle gelir (yüksek, orta, düşük).
Kanıt etiketi değil, anlatımı değiştirir ("README şöyle diyor…"). usta hiçbir
zaman kodun AI tarafından yazıldığını iddia etmez; "üretilmiş kodda ve
tutorial'larda yaygın bir varsayılan" der.

## 8. Seviyeler

| Bölüm | Başlangıç | Orta (ana hedef) | İleri |
|---|---|---|---|
| Bu nedir? | Sade dil ve bir benzetme | Teknik terimler, her biri kısaca tanımlanır | Kısa |
| Temel kavram | Var | İstenirse | Yok |
| Kod parçası | Satır satır | Önemli satırlar | Link ve en kritik tek satır |
| Neden? | Kullanıcıya etkisi | Gerekçe ve etiket | Ödünleşimler ve ölçek |
| Alternatifler | 1-2, sade | 2-3 | 3+, geçiş zorluğuyla |
| Kendini dene | Çoktan seçmeli | Kodda bul | Tasarım ya da refactor muhakemesi |

Üst üste üç doğru cevaptan sonra usta bir üst seviyeye geçmeyi önerir; yardım
gerektiren iki cevaptan sonra bir alta inmeyi önerir. "Evet" almadan seviyeyi
asla değiştirmez.

## 9. Canlı mod

`/usta diff`, bir kodlama oturumunun ardından "az önce ne oldu?" sorusunu
cevaplar.

| Kullanım | Kapsam |
|---|---|
| `/usta diff` | Commit edilmemiş iş: staged, unstaged ve untracked |
| `/usta diff last <n>` | Son n commit |
| `/usta diff since-lesson` | Son dersten bu yana her şey, commit edilmiş ya da edilmemiş |

Çıktı altı bölümden oluşur: katmanlara göre değişiklik özeti, yeni kavramlar,
mimariye etkisi, etiketli kararlar, dikkat edilmesi gerekenler ve tek bir
kontrol sorusuyla birlikte öğrenme önerisi. Yaklaşık 500 satırı aşan
değişikliklerde usta önce özeti gösterir ve nereye odaklanmak istediğini sorar.
Açıklama `.learn/diffs/YYYY-MM-DD-slug.md` dosyasına kaydedilir.

Her git komutuna env dosyaları, anahtarlar, kimlik bilgileri, lock dosyaları ve
`.learn/` için pathspec dışlamaları eklenir. Böylece git'te takip edilen bir
`.env` bile diff'te asla görünmez. Değişen bir env dosyası yalnızca adıyla
bildirilir.

## 10. usta'nın yazdığı dosyalar

```
.learn/
├── project-map.md     stack, katmanlar, entry point'ler, dikkat çeken dosyalar, commit
├── curriculum.md      ders planı ve durumu
├── progress.md        profil ve durum (YAML frontmatter) ile okunabilir bir gövde
├── lessons/           01-overview.md … ; müfredat dışı dersler için 50+
└── diffs/             2026-12-08-auth-middleware.md …
```

İlk yazmadan önce usta, `.learn/` satırını `.gitignore` dosyasına ekleyip
ekleyemeyeceğini bir kez sorar. Yazma izni verilmezse dersleri yalnızca sohbette
anlatmaya devam eder.

## 11. Güvenlik

- **Salt okunur.** Yazma yalnızca `.learn/` klasörüne ve izinle `.gitignore`
  dosyasına yapılır. Claude Code yazmayı yola göre kısıtlayamadığı için bu kural
  skill'in talimatlarında durur ve her test çalıştırmasında kontrol edilir.
- **Secret'lar kapalı.** Env dosyaları (`.env.example` dahil) asla açılmaz;
  yalnızca adları bildirilir. Koda gömülü secret'lar `"<redacted>"` olarak
  gösterilir. Scanner secret dosyalarını okumayı reddeder.
- **Önceden onaylı araçlar dar tutulur.** `allowed-tools` yalnızca salt okunur
  git komutlarını ve Python yorumlayıcısını içerir, `git *` içermez. Komutlar
  tek tek çalıştırılır; böylece bu kurallar eşleşir ve kullanıcıya tekrar tekrar
  onay sorulmaz. Codex `allowed-tools` alanını yok sayar; orada kullanıcının
  sandbox ve onay ayarları geçerlidir.
- **Yalnızca yerel.** usta hiçbir yere bir şey göndermez; dersler projede kalır.

## 12. Kararlar ve gerekçeleri

| Karar | Gerekçe |
|---|---|
| v1 bir plugin değil, skill | Kopyalanacak tek bir klasör; yerleşim (`skills/usta/`) ileride bir plugin'in beklediği yapıyla uyumlu |
| Çıktı sohbette **ve** `.learn/` içinde | Sohbet o an için, dosyalar sonradan dönüp bakmak ve ilerleme için |
| İlk yazmadan önce `.gitignore` izni | Dersler kod ve notlar içerir; kullanıcı aksine karar vermedikçe yerelde kalır |
| Skill dosyaları İngilizce, çıktı İngilizce ya da Türkçe | Tek bir doğruluk kaynağı; sözlük, Türkçenin çeviri gibi değil doğal okunmasını sağlar |
| Dil ilk ve tek başına sorulur | Cevap, sonraki her sorunun dilini belirler (kullanıcı testinden geldi) |
| Varsa kullanıcıya soru soran araçla onboarding | Cevaplar aynı turda gelir, skill'in araç izinleri hâlâ geçerliyken |
| Python stdlib script'leri ve manuel yedek yol | Kurulum adımı yok; Python olmayan makinelerde de çalışır, biraz yavaş olsa da |
| Dar `allowed-tools` (yalnızca salt okunur git) | Ön onay, bir repoyu değiştiren komutları asla kapsamamalı |
| Canlı mod elle tetiklenir | Skill hook kuramaz; `/usta diff` açık ve öngörülebilir |
| Müfredat dışı dersler 50+ numaralı | Ek dersler müfredat numaralarıyla asla çakışmaz |
| Scanner `.claude/`, `.agents/` ve `.codex/` klasörlerini atlar | Projeye kurulmuş usta, projenin kodu gibi anlatılmamalı |
| Claude Code ve Codex için tek skill klasörü | İkisi de Agent Skills biçimini okur; kısa bir köprü bölümü, zamanla birbirinden ayrışacak iki kopyadan iyidir |
| Etiketler sabit sırayla belirlenir | Sorunlar asla "framework kuralı" ya da "en iyi uygulama" etiketinin arkasına saklanmaz |

## 13. v1'in kapsamı dışında kalanlar

- Plugin paketleme, hook'lar ve otomatik tetikleme
- Quiz modu ve aralıklı tekrar (ilerleme dosyası yalnızca cevap geçmişini tutar)
- Python stack'leri için derin içerik (Django, FastAPI ve Flask yalnızca tespit edilir)
- Diyagram üretimi; trace'lerde ASCII özetler kullanılır
- Kullanıcının kodunda herhangi bir düzenleme
