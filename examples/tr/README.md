[English](../README.md) | **Türkçe**

# Örnekler

Bunlar usta'nın gerçek çıktıları. Hepsi [`nextjs-app`](../../tests/fixtures/nextjs-app/)
test fixture'ından üretildi: Next.js 15, Prisma, Zustand ve imzalı bir session
cookie'si kullanan küçük bir görev panosu. Profil orta seviyedeydi ve turun 01.
dersi tamamlanmıştı. Her örneğin İngilizce ve Türkçe hâli var.

| Örnek | Komut | English | Türkçe |
|---|---|---|---|
| Bir trace dersi | `/usta trace delete task` | [en/lesson-trace-delete-task.md](../en/lesson-trace-delete-task.md) | [lesson-trace-delete-task.md](lesson-trace-delete-task.md) |
| Canlı mod açıklaması | `/usta diff` | [en/diff-auth-middleware.md](../en/diff-auth-middleware.md) | [diff-auth-middleware.md](diff-auth-middleware.md) |

**Diff örneği**, fixture'a [`auth-middleware/src/middleware.ts`](../auth-middleware/src/middleware.ts)
dosyasını ekleyen, henüz commit edilmemiş bir değişikliği anlatıyor: giriş
yapmamış ziyaretçiyi `/login` sayfasına yönlendiren bir Next.js middleware'i.
Fixture'ın kendisinde middleware olmadığı için dosya burada duruyor.

**Neler düzenlendi:** metinde hiçbir şey. usta, kullanıcının projesinde linkleri
`.learn/lessons/` ya da `.learn/diffs/` klasörüne göre yazar. Burada GitHub'da
çalışsınlar diye `tests/fixtures/nextjs-app/` klasörünü gösterecek şekilde
yeniden yazıldılar. Satır numaraları aynı.

İngilizce ve Türkçe dosyalar çeviri değil, ayrı çalıştırmaların çıktısı. Bu
yüzden yapı aynı olsa da ifadeler ve bazı ayrıntılar farklı.
