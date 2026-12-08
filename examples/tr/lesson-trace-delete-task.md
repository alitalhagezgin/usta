---
lesson: 50
slug: trace-delete-task
title: "Bir task'ın silinme yolculuğu"
mode: trace
level: intermediate
language: tr
commit: 0351436
date: 2026-12-08
concepts: [optimistic-update, authentication-vs-authorization, idor, async-route-params]
---

# 50. Bir task'ın silinme yolculuğu

## Bu nedir?

"Delete" butonuna bastığın andan SQLite'tan satırın silinmesine kadar geçen yol. Akış dört
dosyadan geçer: bir client component (tarayıcıda da çalışan, olay tutabilen component),
Zustand store'u (birçok component'in ortak okuduğu merkezi state deposu), bir route handler
(bir route'a gelen isteği karşılayan fonksiyon) ve Prisma. Arada service katmanı yok:
route handler Prisma'yı doğrudan çağırır.

## Projende nerede?

1. **Tetikleyici:** [src/components/TaskItem.tsx:22](../../tests/fixtures/nextjs-app/src/components/TaskItem.tsx#L22): `onClick` ile `removeTask(task.id)` çağrılır. Taşınan veri: task'ın `id` string'i (cuid). Butonu [src/components/TaskList.tsx:26](../../tests/fixtures/nextjs-app/src/components/TaskList.tsx#L26) her task için render eder.
2. **Client mantığı:** [src/store/useTaskStore.ts:54](../../tests/fixtures/nextjs-app/src/store/useTaskStore.ts#L54): task önce listeden çıkarılır (optimistic update: sunucu onaylamadan arayüzü önceden güncelleme). ⚠️ burada, aşağıya bak.
3. **Ağ çağrısı:** [src/store/useTaskStore.ts:55](../../tests/fixtures/nextjs-app/src/store/useTaskStore.ts#L55): `fetch` ile `DELETE /api/tasks/:id`. Body yok; `id` URL'de gider. Tarayıcı `taskly_session` cookie'sini kendiliğinden ekler.
4. **Sunucu girişi:** [src/app/api/tasks/[id]/route.ts:30](../../tests/fixtures/nextjs-app/src/app/api/tasks/[id]/route.ts#L30): `[id]` klasörü dinamik segment; `DELETE` export'u bu HTTP method'unu karşılar.
5. **Guard:** [src/app/api/tasks/[id]/route.ts:31](../../tests/fixtures/nextjs-app/src/app/api/tasks/[id]/route.ts#L31): `getSessionUserId()` cookie'nin HMAC imzasını ve süresini kontrol eder ([src/lib/session.ts:44](../../tests/fixtures/nextjs-app/src/lib/session.ts#L44)). Geçersizse 401 ([satır 33](../../tests/fixtures/nextjs-app/src/app/api/tasks/[id]/route.ts#L33)). Bu authentication (kim olduğunu kanıtlama); authorization (neye izin olduğu) burada yok.
6. **Validation:** yok. Body olmadığı için zod şeması da yok; `id` olduğu gibi kullanılır.
7. **İş mantığı:** yok; service katmanı yok.
8. **Veri erişimi:** [src/app/api/tasks/[id]/route.ts:37](../../tests/fixtures/nextjs-app/src/app/api/tasks/[id]/route.ts#L37): `db.task.delete({ where: { id } })`. ⚠️ sahiplik kontrolü yok. Tablo: `Task` modeli, [prisma/schema.prisma:19](../../tests/fixtures/nextjs-app/prisma/schema.prisma#L19). → dış sistem: SQLite.
9. **Yanıt:** [src/app/api/tasks/[id]/route.ts:38](../../tests/fixtures/nextjs-app/src/app/api/tasks/[id]/route.ts#L38): `200` ve `{ ok: true }`.
10. **Arayüze dönüş:** hiçbir şey olmaz. Store yanıtı okumaz ([src/store/useTaskStore.ts:55](../../tests/fixtures/nextjs-app/src/store/useTaskStore.ts#L55)); liste 2. adımda zaten güncellenmişti.

## Nasıl çalışıyor?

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

En önemli adım, handler'ın kendisi:

[src/app/api/tasks/[id]/route.ts:30-39](../../tests/fixtures/nextjs-app/src/app/api/tasks/[id]/route.ts#L30-L39)

```ts
export async function DELETE(_request: Request, { params }: Params) {
  const userId = await getSessionUserId();
  if (!userId) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  const { id } = await params;
  await db.task.delete({ where: { id } });
  return NextResponse.json({ ok: true });
}
```

- **Satır 31-34:** `userId` bulunur ve yoksa istek reddedilir. Buraya kadar her şey doğru.
- **Satır 36:** Next.js 15'te `params` bir Promise; bu yüzden `await` ediliyor ([satır 6](../../tests/fixtures/nextjs-app/src/app/api/tasks/[id]/route.ts#L6)'daki `Params` tipi bunu söylüyor).
- **Satır 37:** `userId` hesaplandı ama sorguda hiç kullanılmıyor. `where` yalnızca `id` içeriyor.

Aynı dosyadaki `PATCH` handler'ı ile karşılaştır: [src/app/api/tasks/[id]/route.ts:20-26](../../tests/fixtures/nextjs-app/src/app/api/tasks/[id]/route.ts#L20-L26). Orada `where` içinde `ownerId: userId` var ve eşleşme yoksa 404 dönüyor. İki kardeş handler, iki farklı kalıp.

Bu hata arayüzden görünmez: senin arayüzün yalnızca kendi task'larını listeler
([src/app/api/tasks/route.ts:13](../../tests/fixtures/nextjs-app/src/app/api/tasks/route.ts#L13)), yani butonlar hep senin id'lerini gönderir. Sorun, isteği elle (devtools, `curl`) başka bir id ile gönderen biri çıktığında ortaya çıkar. Usta işi kapı kilidi gibi: kapı kolu sadece içeriden görünüyor diye kilitsiz bırakılmaz.

## Neden böyle?

| Karar | Etiket | Gerekçe | Kanıt |
|---|---|---|---|
| `DELETE`'te sahiplik kontrolü yok | ⚠️ Sorunlu (önem: yüksek) | Giriş yapmış herhangi bir kullanıcı, id'sini bildiği başka birinin task'ını silebilir (IDOR: URL'deki ID değiştirilerek başkasının kaydına erişilmesi). Id'ler tahmin etmesi zor cuid'ler, ama `/tasks/<id>` linklerinde görünüyor ([src/components/TaskItem.tsx:19](../../tests/fixtures/nextjs-app/src/components/TaskItem.tsx#L19)); gizlilik yetki yerine geçmez. | [src/app/api/tasks/[id]/route.ts:37](../../tests/fixtures/nextjs-app/src/app/api/tasks/[id]/route.ts#L37); muhtemel sebep: `PATCH`'teki kalıp buraya taşınmamış |
| Var olmayan id için `delete` | ⚠️ Sorunlu (önem: düşük) | Prisma'nın `delete` metodu kayıt bulamazsa hata fırlatır; handler bunu yakalamadığı için istemci 404 yerine 500 alır. | [src/app/api/tasks/[id]/route.ts:37](../../tests/fixtures/nextjs-app/src/app/api/tasks/[id]/route.ts#L37) |
| Önce listeden çıkar, sonra sunucuya sor | 🤷 Keyfi / AI varsayılanı | Arayüz anında tepki verir. Bekleyerek silmek de aynı derecede geçerli. `toggleTask` için aynı tercih yorumla yazılmış ([src/store/useTaskStore.ts:44](../../tests/fixtures/nextjs-app/src/store/useTaskStore.ts#L44)); silme için yorum yok. | muhtemel sebep: toggle ile tutarlılık |
| Yanıt kontrol edilmiyor, geri alma yok | ⚠️ Sorunlu (önem: düşük) | Sunucu 401 veya 500 dönse de task ekrandan kaybolur; sayfa yenilenince geri gelir. Kullanıcı silindiğini sanır. | [src/store/useTaskStore.ts:55](../../tests/fixtures/nextjs-app/src/store/useTaskStore.ts#L55) |
| `await params` | 🔒 Framework kuralı | Next.js 15'te route handler'ların `params` değeri asenkron. | [src/app/api/tasks/[id]/route.ts:6](../../tests/fixtures/nextjs-app/src/app/api/tasks/[id]/route.ts#L6) |
| Cookie `sameSite: "lax"` | ✅ En iyi uygulama | Başka bir siteden gönderilen `fetch` ile `DELETE` isteğine tarayıcı cookie eklemez; CSRF'e (kullanıcının cookie'siyle başka siteden sahte istek gönderilmesi) karşı ilk savunma. | [src/lib/session.ts:25](../../tests/fixtures/nextjs-app/src/lib/session.ts#L25) |

## Farklı olsaydı ne olurdu?

| Alternatif | Ne zaman daha iyi | Bu projede ne değişir | Maliyet |
|---|---|---|---|
| Olduğu gibi bırak | Hiçbir zaman, uygulama tek kullanıcılı değilse | Hiçbir dosya değişmez. Demo kullanıcının ([README.md:15](../../tests/fixtures/nextjs-app/README.md#L15)) yanında ikinci bir kullanıcı açıldığı an risk gerçek olur. | Sıfır kod; güvenlik açığı açık kalır |
| `deleteMany({ where: { id, ownerId: userId } })` ve `count === 0` → 404 | Şimdi; kalıp zaten aynı dosyada var | Yalnızca [src/app/api/tasks/[id]/route.ts:37-38](../../tests/fixtures/nextjs-app/src/app/api/tasks/[id]/route.ts#L37-L38) değişir, [satır 20-26](../../tests/fixtures/nextjs-app/src/app/api/tasks/[id]/route.ts#L20-L26)'nın aynısı olur. `deleteMany` kayıt bulamayınca hata fırlatmadığı için 500 sorunu da kapanır. | Tek dosya, 4-5 satır |
| Önce `findUnique`, `ownerId`'yi karşılaştır, sonra `delete` | Başkasının task'ı için 403, olmayan task için 404 ayırmak istersen | Aynı handler'da iki sorgu olur. 403 dönmek, o id'nin var olduğunu da söyler; bu yüzden çoğu API ikisine de 404 döner. | İki sorgu, biraz daha kod |
| Store'da `res.ok` kontrolü ve geri alma | Silme hatalarını kullanıcıya göstermek istersen | [src/store/useTaskStore.ts:53-56](../../tests/fixtures/nextjs-app/src/store/useTaskStore.ts#L53-L56): önceki listeyi sakla, hata olursa geri koy ve `error` alanını doldur ([satır 7](../../tests/fixtures/nextjs-app/src/store/useTaskStore.ts#L7)'de zaten var). | Tek dosya; `toggleTask` için de aynısı gerekir |

## Kendini dene

Oturumunun süresi dolmuş (cookie 7 günü geçmiş) ama `/tasks` sayfası tarayıcıda hâlâ açık. Delete'e basıyorsun.

1. Sunucu hangi status code ile yanıt verir? Dosya ve satır ver.
2. Ekranda ne görürsün ve sayfayı yenileyince ne olur? Neden? Store'daki ilgili satırları göster.

## Daha derine

- [Next.js dokümantasyonu: Route Handlers ve dinamik segmentler](https://nextjs.org/docs)
- [Prisma dokümantasyonu: CRUD, `delete` ve `deleteMany`](https://www.prisma.io/docs)
- [OWASP Cheat Sheet Series: Authorization / IDOR](https://cheatsheetseries.owasp.org)
