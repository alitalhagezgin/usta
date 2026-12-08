---
date: 2026-12-08
scope: uncommitted
base: 0351436
head: working tree
files_changed: 1
lines_changed: 16
level: intermediate
language: tr
---

# Diff: oturum kontrolü için middleware

## Değişiklik özeti

Giriş yapmamış ziyaretçiyi `/tasks` sayfalarına ulaşmadan önce `/login` sayfasına yönlendiren bir middleware eklenmiş.

| Dosya | Katman | Değişiklik | Ne yapıyor |
|---|---|---|---|
| [src/middleware.ts](../auth-middleware/src/middleware.ts) | Yeni: istek öncesi katman (cross-cutting) | +16 / -0 (yeni dosya) | `taskly_session` cookie'si yoksa `/login?from=<yol>` adresine yönlendirir |

`.gitignore` dosyasındaki `.learn/` satırı usta'nın kendi eklemesi; burada sayılmadı.

## Yeni kavramlar

| Kavram | Tanım | Nerede | Senin için |
|---|---|---|---|
| middleware | istek handler'a ulaşmadan önce çalışan ara katman fonksiyonu | [middleware.ts:4](../auth-middleware/src/middleware.ts#L4) | yeni |
| `config.matcher` | middleware'in hangi URL'lerde çalışacağını seçen desen listesi | [middleware.ts:15](../auth-middleware/src/middleware.ts#L15) | yeni |
| `NextResponse.redirect` / `NextResponse.next()` | isteği başka adrese çevirmek / yoluna devam ettirmek | [middleware.ts:9](../auth-middleware/src/middleware.ts#L9), [middleware.ts:11](../auth-middleware/src/middleware.ts#L11) | yeni |
| Katmanlı savunma (defense in depth) | aynı kontrolü birden fazla katmanda yapmak; biri atlanırsa diğeri yakalar | [middleware.ts:6](../auth-middleware/src/middleware.ts#L6) + [tasks/page.tsx:7](../../tests/fixtures/nextjs-app/src/app/tasks/page.tsx#L7) | yeni |

## Mimariye etkisi

Önce: oturum kontrolü sadece her sayfanın ve route'un içindeydi (proje haritası "No `middleware.ts`" diyordu). Şimdi `/tasks` istekleri sayfadan önce yeni bir kapıdan geçiyor. API route'ları bu kapıdan geçmiyor.

```
GET /tasks/abc
  └─▶ middleware                 src/middleware.ts:5   (cookie var mı? sadece varlık)
        ├─ yok  ─▶ 307 /login?from=/tasks/abc          src/middleware.ts:9
        └─ var  ─▶ TaskDetailPage                      src/app/tasks/[id]/page.tsx:9
                    └─▶ getSessionUserId (imza + süre) src/lib/session.ts:32
                          ├─ geçersiz ─▶ redirect("/login")   src/app/tasks/[id]/page.tsx:11
                          └─ geçerli  ─▶ db.task.findFirst    src/app/tasks/[id]/page.tsx:15
```

## Kararlar

| Karar | Etiket | Gerekçe | Kanıt |
|---|---|---|---|
| Dosya `src/middleware.ts`, fonksiyon adı `middleware`, ayar `config.matcher` | 🔒 Framework kuralı | Next.js middleware'i bu dosya adından ve export adından bulur; `src/` klasörü kullanıldığı için dosya `src/` altında olmalı | Next.js dokümantasyonu (genel bilgi) |
| Matcher sadece `/tasks/:path*` | ✅ En iyi uygulama | API route'ları ([api/tasks/route.ts:7](../../tests/fixtures/nextjs-app/src/app/api/tasks/route.ts#L7)) zaten 401 JSON döner; `fetch` çağrısına HTML redirect dönmek store'u bozardı | muhtemel sebep |
| Sayfalardaki `getSessionUserId` kontrolleri yerinde bırakılmış | ✅ En iyi uygulama | Middleware hızlı bir ön filtre; asıl doğrulama veriye yakın yerde kalıyor | muhtemel sebep |
| Middleware cookie'nin sadece varlığına bakıyor, imzayı ve süreyi doğrulamıyor | ⚠️ Sorunlu (önem: düşük) | `session.ts` Node'un `crypto` modülünü ve `next/headers` kullanıyor ([session.ts:1-2](../../tests/fixtures/nextjs-app/src/lib/session.ts#L1)); Next.js 15'te middleware varsayılan olarak Edge runtime'da çalışır ve Node `crypto` orada yoktur | muhtemel sebep; dosyadaki yorum sadece amacı söylüyor ([middleware.ts:3](../auth-middleware/src/middleware.ts#L3)) |
| Cookie adı `"taskly_session"` elle tekrar yazılmış | ⚠️ Sorunlu (önem: düşük) | `COOKIE_NAME` sabiti [session.ts:4](../../tests/fixtures/nextjs-app/src/lib/session.ts#L4) içinde export edilmiyor | muhtemel sebep |
| `from` parametresi yazılıyor ama okunmuyor | 🤷 Keyfi / AI varsayılanı | Giriş sonrası her zaman `/tasks` adresine gidiliyor ([LoginForm.tsx:27](../../tests/fixtures/nextjs-app/src/components/LoginForm.tsx#L27)); yarım kalmış bir "geri dön" özelliği | muhtemel sebep |

### Farklı olsaydı ne olurdu? (varlık kontrolü kararı)

| Alternatif | Ne zaman daha iyi | Bu projede ne değişir | Maliyet |
|---|---|---|---|
| Middleware'de HMAC'i Web Crypto (`crypto.subtle`) ile doğrulamak | Sahte veya süresi geçmiş cookie'nin sayfaya hiç ulaşmaması istenirse | [session.ts:15](../../tests/fixtures/nextjs-app/src/lib/session.ts#L15) içindeki `sign` mantığının Edge uyumlu ikinci bir kopyası gerekir; iki imza kodu aynı hex çıktıyı üretmek zorunda | orta: iki yerde bakım, test gerekir |
| Middleware'i hiç eklememek (eski hâl) | Sayfa sayısı az kalacaksa | [tasks/page.tsx:7](../../tests/fixtures/nextjs-app/src/app/tasks/page.tsx#L7) ve [tasks/[id]/page.tsx:10](../../tests/fixtures/nextjs-app/src/app/tasks/[id]/page.tsx#L10) zaten yönlendiriyor; sadece `from` özelliği kaybolur | yok |
| Olduğu gibi bırakmak | Sayfa kontrolleri kalacağı sürece | Güvenlik açısından bugün fark yok; middleware sadece UX hızlandırıcısı | düşük, ama sayfa kontrolleri silinirse açık doğar |

## Dikkat edilmesi gerekenler

- ⚠️ **Doğrulanmamış girdiye güvenen kontrol** (önem: düşük). [middleware.ts:6](../auth-middleware/src/middleware.ts#L6) içeriğe bakmıyor: `taskly_session=x` gibi bir cookie middleware'den geçer. Bugün sorun yok, çünkü sayfalar [session.ts:37-44](../../tests/fixtures/nextjs-app/src/lib/session.ts#L37) ile imzayı ve süreyi tekrar kontrol ediyor. Risk: biri ileride "middleware zaten koruyor" deyip sayfalardaki kontrolü silerse, sahte cookie ile sayfa render olur. [tasks/[id]/page.tsx:15](../../tests/fixtures/nextjs-app/src/app/tasks/[id]/page.tsx#L15) içindeki `userId` de o zaman `null` olur.
- ⚠️ **Tekrarlanan cookie adı** (önem: düşük). [session.ts:4](../../tests/fixtures/nextjs-app/src/lib/session.ts#L4) içindeki adı değiştirirsen [middleware.ts:5](../auth-middleware/src/middleware.ts#L5) eski adı arar. Sonuç: giriş yapan herkes `/tasks` yerine sürekli `/login` sayfasına döner.
- ⚠️ **`from` parametresi** (önem: düşük). Şu an ölü veri. İleride `LoginForm` bunu okuyup yönlendirirse, sadece `/` ile başlayan iç yolları kabul etmeli; yoksa `?from=https://kotu-site.com` bir open redirect (sitenin başka siteye yönlendirmek için kullanılması) olur.
- Değişmeyen: proje haritasındaki yüksek önemli ⚠️ (`DELETE /api/tasks/:id` sahiplik kontrolü yok, [api/tasks/[id]/route.ts:37](../../tests/fixtures/nextjs-app/src/app/api/tasks/[id]/route.ts#L37)) bu değişiklikle düzelmedi; matcher API'yi kapsamıyor ve kapsasa da sahiplik değil sadece giriş kontrolü yapardı.

Kontrol edilenler: auth ve sahiplik, doğrulanmamış girdi, secret'lar, redirect hedefleri, mevcut kontrollerin silinip silinmediği, tekrarlanan mantık.

## Öğrenme önerisi

Bu konu müfredatındaki **06. ders (Auth: imzalı session cookie)** kapsamında; müfredat "middleware yok" diyordu, o ders artık middleware'i de anlatacak. Şu anki dersin 02 (klasör yapısı). Bu kararı hemen derinleştirmek istersen: `/usta why middleware`.

**Kendini dene:** Tarayıcıda `taskly_session` cookie'sinin değerini elle `abc` yapıp `/tasks` adresini açtığını düşün. Middleware seni durdurur mu? Durdurmuyorsa seni hangi dosyanın hangi satırı `/login` sayfasına gönderir, ve `getSessionUserId` tam olarak hangi satırda `null` döner?

**Cevap:** _bekliyor_

## Daha derine

- Next.js dokümantasyonu (Middleware ve Edge runtime): https://nextjs.org/docs
- MDN, Web Crypto API: https://developer.mozilla.org/en-US/docs/Web/API/Web_Crypto_API
