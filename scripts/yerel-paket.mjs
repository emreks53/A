// Telefon uygulamasının paketine kitap PDF'leri konmaz (çok yer tutar); uygulama onları siteden okur. Videoların
// küçük çözünürlükleri de konmaz (videolar pakette, uygulama asıllarını oynatır; derleme OKU_SURUMSUZ=1 ile).
// "npm run build" sonrası, "cap sync" öncesi çalışır.
import { existsSync, rmSync } from 'node:fs';
import { resolve } from 'node:path';

const dizin = resolve('dist/kitaplar');
if (existsSync(dizin)) {
  rmSync(dizin, { recursive: true });
  console.log('dist/kitaplar pakete konmadı (PDF\'ler siteden okunur)');
}

for (const boy of ['480', '360']) {
  const surum = resolve('dist/videolar', boy);
  if (existsSync(surum)) {
    rmSync(surum, { recursive: true });
    console.log(`dist/videolar/${boy} pakete konmadı (uygulama asıl videoları oynatır)`);
  }
}
rmSync(resolve('dist/videolar/surumler.json'), { force: true });
