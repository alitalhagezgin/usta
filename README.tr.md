# usta

**Vibe coding ile yazdığın projeyi, kendi kodundan öğren.**

*Usta: çırağına zanaatini öğreten kişi.*

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![CI](https://github.com/alitalhagezgin/usta/actions/workflows/ci.yml/badge.svg)](https://github.com/alitalhagezgin/usta/actions/workflows/ci.yml)

[English](README.md) | **Türkçe**

usta, [Claude Code](https://code.claude.com/docs/en/overview) ve
[OpenAI Codex](https://developers.openai.com/codex/skills) için bir agent
skill'i. Projende `/usta` (Codex'te `$usta`) yazarsın; sana kişisel bir
müfredat çıkarır ve her dersi kendi
dosyalarından anlatır. Tıklanabilir dosya ve satır referansları verir, her
tasarım kararını dürüstçe etiketler ve bir karar başka türlü verilseydi *senin*
projende neyin değişeceğini gösterir.

<!--
DEMO GÖRSELİ: bu yorumu bir dersin ekran görüntüsü ya da GIF'iyle değiştir, örneğin
![Claude Code'da bir usta dersi](docs/assets/demo-tr.png)
Nasıl alınır: usta'yı tests/fixtures/nextjs-app içine kur (Hızlı başlangıç),
dil olarak Türkçe seç, `/usta trace delete task` çalıştır ve sohbeti adım
listesinden "Neden böyle?" tablosuna kadar yakala. docs/assets/demo-tr.png
(ya da demo-tr.gif) olarak kaydet.
-->

`nextjs-app` test fixture'ında üretilmiş [gerçek bir dersten](examples/tr/lesson-trace-delete-task.md)
(`/usta trace delete task`):

```
[Delete butonu]                       src/components/TaskItem.tsx:22
   └─▶ removeTask(task.id)            src/store/useTaskStore.ts:53
         ├─ listeden çıkar (önce)     src/store/useTaskStore.ts:54
         └─▶ DELETE /api/tasks/:id    src/store/useTaskStore.ts:55  (fetch, body yok)
               └─▶ DELETE handler     src/app/api/tasks/[id]/route.ts:30
                     ├─ getSessionUserId → yoksa 401   src/app/api/tasks/[id]/route.ts:31
                     └─▶ db.task.delete({ id })        src/app/api/tasks/[id]/route.ts:37
                           │   ⚠️ ownerId kontrolü yok
                           └─▶ SQLite (Task)   → dış sistem
               ◀── 200 { ok: true }  (store bu yanıta bakmaz)
```

| Karar | Etiket | Gerekçe |
|---|---|---|
| `await params` | 🔒 Framework kuralı | Next.js 15'te route handler'ların `params` değeri asenkron. |
| `DELETE`'te sahiplik kontrolü yok | ⚠️ Sorunlu (önem: yüksek) | Giriş yapmış herhangi bir kullanıcı, id'sini bildiği başka birinin task'ını silebilir. |

## Neden

AI araçları, bir uygulamayı anlamadan önce çalışır hâle getirmeni sağlıyor. Kod
çalışıyor, ama yapı, arkasındaki kararlar ve ödünleşimler kara kutu olarak
kalıyor: hangi klasör ne iş yapıyor, neden bir store var, o auth kontrolü yeterli
mi? Genel tutorial'lar pek yardımcı olmuyor, çünkü senin projeni değil, *bir*
projeyi anlatıyorlar.

usta projeni okur ve sana geri anlatır; önce büyük resmi, sonra ayrıntıları.
Amaç daha fazla kod üretmek değil, anlamak: usta kaynak koduna asla dokunmaz.

## usta'yı farklı kılan ne

1. **Projene özgü "ya başka türlü olsaydı" analizi.** usta her önemli kararda,
   alternatif seçilseydi *bu* projede somut olarak neyin değişeceğini gösterir:
   hangi dosyalar, hangi satırlar, hangi davranış ve maliyeti ne olur. "Redux
   daha çok boilerplate ister" demez; "`useTaskStore.ts` bir slice ve bir store
   dosyasına bölünür, onu çağıran üç component `useSelector` kullanmaya geçer"
   der.
2. **Dürüst karar etiketleri.** Her önemli yapı ✅ en iyi uygulama, 🔒 framework
   kuralı, 🤷 keyfi / AI varsayılanı ya da ⚠️ sorunlu etiketlerinden birini alır.
   Kanıt README'den, yorumlardan ya da commit'lerden gelir; yoksa açıkça
   "muhtemel sebep" yazılır. 🤷 etiketi, tutorial'ların nadiren söylediği şeyi
   söyler: bu çalışıyor, ama bilinçli bir seçim olduğunu gösteren hiçbir iz yok.
3. **Mimari öncelikli, kalıcı ve iki dilli.** Proje haritası, kaldığın yeri
   hatırlayan bir müfredat, baştan sona trace'ler, ilerleme takibi ve İngilizce
   ya da Türkçe doğal bir anlatım.

## Özellikler

- **Proje turu:** projende gerçekten ne varsa ondan kurulan 6-10 derslik bir
  müfredat.
- **Koduna bağlı dersler:** her iddianın doğrulanmış bir `path:line` linki var;
  kod parçaları birebir alınır ve satır satır açıklanır.
- **Derinlemesine inceleme:** bir klasör ya da dosya, bir kavram, bir özelliğin
  trace'i ya da tek bir karar.
- **Canlı mod:** `/usta diff`, bir kodlama oturumundan sonra neyin değiştiğini,
  bunun mimariye etkisini ve neye bir kez daha bakılması gerektiğini anlatır.
- **Aktif öğrenme:** her ders, kendi kodundan cevaplayacağın bir soruyla biter;
  cevaptan önce ipucu gelir.
- **Üç seviye** (başlangıç, orta, ileri), tek şablondan; cevaplarına göre
  seviye önerileri.
- **İngilizce ve Türkçe** çıktı; başta seçilir ve profilinde saklanır.
- **Salt okunur ve yerel:** dersler projendeki `.learn/` klasörüne kaydedilir;
  hiçbir yere gönderilmez.

## Hızlı başlangıç

**Gereksinimler:** [Claude Code](https://code.claude.com/docs/en/overview) ya
da [OpenAI Codex](https://developers.openai.com/codex/skills). İsteğe bağlı: git
(geçmiş ve canlı mod için) ve Python 3.8+ (daha hızlı tarama; Python yoksa usta,
agent'ın kendi dosya araçlarıyla tarar).

**1. usta'yı indir**

```bash
git clone https://github.com/alitalhagezgin/usta.git
```

**2. Projene kur** (kopya `skills/usta/` altına düşsün diye önce `skills`
klasörünü oluştur). Aşağıdaki komutlar Claude Code içindir; Codex için
aşağıdaki "usta'yı Codex'te kullanmak" bölümüne bak.

macOS / Linux / Git Bash:

```bash
mkdir -p <projen>/.claude/skills
cp -r usta/skills/usta <projen>/.claude/skills/
test -f <projen>/.claude/skills/usta/SKILL.md && echo "usta kuruldu"
```

Windows PowerShell:

```powershell
New-Item -ItemType Directory -Force "<projen>\.claude\skills" | Out-Null
Copy-Item -Recurse "usta\skills\usta" "<projen>\.claude\skills\"
Test-Path "<projen>\.claude\skills\usta\SKILL.md"   # True yazmalı
```

`<projen>`, Claude Code'u açtığın klasördür (projenin kökü), bir alt klasör
değil. usta'yı bütün projelerinde kullanmak istersen `~/.claude/skills/usta/`
altına kopyala (Windows: `%USERPROFILE%\.claude\skills\usta\`).

**3. Çalıştır.** Projende yeni bir Claude Code oturumu aç ve `/usta` komutunu
terminaline değil, Claude Code'a yaz. usta önce dilini sorar, sonra seviyeni,
hedefini ve `.learn/` klasörünü `.gitignore` dosyasına ekleyip ekleyemeyeceğini.

**Sorun giderme**

- *`/usta` tanınmıyor:* skill'ler oturum başlarken yüklenir; yeni bir oturum
  aç. Yukarıdaki kontrolün `True` ya da `usta kuruldu` yazdığından emin ol.
- *"Python bulunamadı, projeyi elle taradım":* usta Python olmadan da çalışır.
  Windows'ta `python3` çoğu zaman Microsoft Store'un yer tutucusunu açar.
  Python'u [python.org](https://www.python.org/downloads/) adresinden ya da
  `winget install Python.Python.3.13` ile kur, veya *Ayarlar → Uygulamalar →
  Gelişmiş uygulama ayarları → Uygulama yürütme diğer adları* altında
  `python.exe` ve `python3.exe` kısayollarını kapat.
- *İzin soruları:* usta salt okunur git komutlarını ve Python'u önceden onaylı
  ister ve yalnızca `.learn/` klasörüne yazar. Claude Code yine de dosya
  yazmadan önce sorabilir; izin vermezsen usta dersleri yalnızca sohbette
  anlatmaya devam eder.

### usta'yı Codex'te kullanmak

usta açık [Agent Skills](https://agentskills.io) biçimini izler, bu yüzden aynı
klasör OpenAI Codex'te de çalışır. Codex skill'leri `.agents/skills/` altında
(projede, çalıştığın klasörden repo köküne kadar) ve `~/.agents/skills/`
altında (bütün projeler için) arar.

macOS / Linux / Git Bash:

```bash
mkdir -p <projen>/.agents/skills
cp -r usta/skills/usta <projen>/.agents/skills/
test -f <projen>/.agents/skills/usta/SKILL.md && echo "usta kuruldu"
```

Windows PowerShell:

```powershell
New-Item -ItemType Directory -Force "<projen>\.agents\skills" | Out-Null
Copy-Item -Recurse "usta\skills\usta" "<projen>\.agents\skills\"
Test-Path "<projen>\.agents\skills\usta\SKILL.md"   # True yazmalı
```

Projende yeni bir Codex oturumu aç ve `$usta` yaz ya da usta'yı `/skills`
menüsünden seç. Codex bir skill'i tek bir mesaj için uygular; bu yüzden usta
sana bir şey sorduğunda `$usta <cevabın>` diye cevap ver (usta bunu hatırlatır).

- *usta görünmüyor:* Codex'i yeniden başlat; skill'ler açılışta bulunur. Eski
  Codex sürümleri `.agents/skills/` yerine `~/.codex/skills/` klasörünü okur.
- *İzinler:* usta'nın önceden onaylı komutları bir Claude Code özelliğidir.
  Codex'te sandbox ve onay ayarların belirler; usta'nın tek ihtiyacı dosya
  okumak, salt okunur git komutları çalıştırmak ve `.learn/` klasörüne yazmak.

## Komutlar

| Komut | Ne yapar |
|---|---|
| `/usta` | İlk çalıştırma: onboarding, müfredat, ders 01. Sonrakiler: sıradaki ders. |
| `/usta <path>` | Bir klasörü ya da dosyayı anlatır: rolü, onu kimin kullandığı, onun neyi kullandığı. `path:line` da kabul eder. |
| `/usta <kavram>` | Bir kavramı (ör. `middleware`, `auth`) senin kodun üzerinden anlatır ya da projenin onu kullanmadığını açıkça söyler. |
| `/usta trace <özellik>` | Bir özelliği tıklamadan veritabanına ve geri dönüşe kadar baştan sona izler. |
| `/usta why <karar>` | Proje neden X'i yapıyor: kanıt, etiket, alternatifler ve buradaki maliyetleri. |
| `/usta diff` | Commit edilmemiş değişiklikleri açıklar. |
| `/usta diff last <n>` | Son n commit'i açıklar. |
| `/usta diff since-lesson` | Son dersinden bu yana olan her şeyi açıklar. |
| `/usta progress` | Müfredatını, kavram defterini ve cevaplarını gösterir. |
| `/usta level <seviye>` | `başlangıç`, `orta` ya da `ileri` (İngilizce: `beginner`, `intermediate`, `advanced`). |

Codex'te her komut `$usta` ile başlar (`$usta trace login`).
Düz sorular da çalışır: "login nasıl çalışıyor?" bir trace'e, "neden Prisma?"
bir `why` dersine dönüşür.

## Nasıl çalışır

```
[A] Keşif ──▶ [B] Müfredat ──▶ [C] Ders ──▶ [D] Pekiştirme ──▶ [E] İlerleme
     └──▶ .learn/project-map.md (önbellek)              .learn/progress.md
```

**A. Keşif:** stack'in, entry point'lerin, klasör ağacının ve import grafiğinin
taranması; üstüne README, config dosyaları ve git geçmişi. **B. Müfredat:**
projende gerçekten olan konulardan 6-10 ders. **C. Ders:** her derste tek fikir.
**D. Pekiştirme:** ipuçlu bir kontrol sorusu. **E. İlerleme:** seviye, dersler,
kavramlar ve cevaplar; böylece bir sonraki oturum kaldığın yerden devam eder.

**Bir dersin anatomisi**

| Bölüm | Ne alırsın |
|---|---|
| Bu nedir? | O şey ve projendeki görevi |
| Projende nerede? | En büyük birimden başlayarak doğrulanmış 2-6 `path:line` linki |
| Nasıl çalışıyor? | Gerçek bir kod parçası (en fazla ~20 satır), satır numarasıyla açıklanır |
| Neden böyle? | Kanıtıyla ya da "muhtemel sebep" notuyla etiketlenmiş kararlar |
| Farklı olsaydı ne olurdu? | En az iki alternatif ve dosyalarında neyin değişeceği |
| Temel kavram | Başlangıç seviyesi için: bir benzetme ve önce bilmen gereken tek fikir |
| Kendini dene | Kendi kodundan cevaplayacağın bir soru |
| Daha derine | 1-3 resmî doküman linki |

**Karar etiketleri**

| Etiket | Anlamı |
|---|---|
| ✅ En iyi uygulama | Bu bağlamda doğru ve yerleşik seçim |
| 🔒 Framework kuralı | Tercih değil: framework bunu zorunlu kılıyor |
| 🤷 Keyfi / AI varsayılanı | Çalışır, ama eşit derecede geçerli alternatifler var; bilinçli bir seçim izi yok |
| ⚠️ Sorunlu | Güvenlik açığı, hata, ölçeklenmeyen yapı ya da bilinen bir anti-pattern; önem derecesiyle |

Daha fazla ayrıntı: [docs/tr/DESIGN.md](docs/tr/DESIGN.md). Tam örnekler:
[examples/tr/](examples/tr/).

## Seviyeler

| | Başlangıç | Orta | İleri |
|---|---|---|---|
| Anlatım | Sade dil ve benzetmeler | Teknik terimler, kısaca tanımlanır | Kısa ve doğrudan |
| Kod | Satır satır | Önemli satırlar | En kritik tek satır |
| Alternatifler | 1-2, sade | 2-3 | 3+, geçiş zorluğuyla |
| Kontrol sorusu | Çoktan seçmeli | Kodda bul | Tasarım ya da refactor muhakemesi |

Üst üste üç doğru cevap verirsen usta daha derine inmeyi önerir; iki zorlanmada
yavaşlamayı önerir. Sormadan seviyeni asla değiştirmez.

## Gizlilik ve güvenlik

- **Salt okunur.** usta kaynak koduna asla dokunmaz. Yalnızca `.learn/`
  klasörüne yazar ve sen "evet" dersen `.learn/` satırını `.gitignore`
  dosyasına ekler.
- **Secret'lar kapalı.** `.env` dosyaları (`.env.example` dahil) asla açılmaz;
  usta yalnızca var olduklarını söyler. Kodda bulunan secret'lar `"<redacted>"`
  olarak gösterilir. Diff'ler env, anahtar ve kimlik bilgisi dosyalarını her
  zaman dışarıda bırakır.
- **Dar izinler.** Claude Code'da yalnızca salt okunur git komutları ve Python
  önceden onaylıdır.
- **Yalnızca yerel.** Dersler projende kalır. usta, normal Claude Code ya da
  Codex oturumunun ötesinde hiçbir yere bir şey göndermez.

## Desteklenen stack'ler

| Destek | Stack'ler |
|---|---|
| Derin (stack rehberi, yaşam döngüsü, tipik sorunlar) | Next.js (App ve Pages Router), React (Vite, Create React App), Node.js / Express, Spring Boot (Maven, Gradle) |
| Tespit edilir, genel bilgiyle anlatılır | NestJS, Fastify, Koa, Vue, Nuxt, SvelteKit, Angular, Django, FastAPI, Flask, Go, Rust |

Her projede tur yapılabilir: mimari, kararlar ve trace'ler her yerde çalışır.
Derin destek, stack'e özgü kuralları, istek yaşam döngüsünü ve yaygın tuzakları
ekler.

## Yol haritası

- Plugin paketi ve bir kodlama oturumundan sonra `/usta diff` öneren isteğe
  bağlı bir hook
- Cevap geçmişi üzerine kurulu quiz modu ve aralıklı tekrar
- Django ve FastAPI için derin stack rehberleri
- Daha fazla çıktı dili
- ASCII trace'lerin yanında isteğe bağlı diyagramlar (Mermaid)

## Katkı

Katkılara açığız; özellikle yeni stack rehberleri ve kavram kartları. Ayrıntılar
[CONTRIBUTING.md](CONTRIBUTING.md) dosyasında (İngilizce). Testler yalnızca
Python standart kütüphanesini kullanır: `python -m unittest discover -s tests`.

## Lisans

[MIT](LICENSE) © 2026 Ali Talha Gezgin
