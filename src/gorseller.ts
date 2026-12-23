/** Yüklenemeyen görselin yerinde tarayıcının kırık resim simgesi görünmez (arkasındaki renk kalır; styles.css
    img[data-yok]); internet gelince yeniden denenir. Bütün ekranlardaki görseller için bir kez çağrılır. */
export function gorselleriKoru(): void {
  const isaretle = (yok: boolean) => (e: Event) => {
    if (e.target instanceof HTMLImageElement) e.target.toggleAttribute('data-yok', yok);
  };
  // (görsellerin "error" ve "load" olayları yukarı çıkmaz, yalnız inerken yakalanır)
  document.addEventListener('error', isaretle(true), true);
  document.addEventListener('load', isaretle(false), true);
  // ana ekranın görseli bu betikten önce hata almış olabilir
  const ana = document.querySelector<HTMLImageElement>('.bg__img');
  if (ana?.complete && !ana.naturalWidth) ana.setAttribute('data-yok', '');
  window.addEventListener('online', () => {
    for (const g of document.querySelectorAll<HTMLImageElement>('img[data-yok][src]')) g.src = g.src;
  });
}

/** Ana ekranın görseli ilk ziyarette service worker'dan önce iner, önbelleğine girmez: internetsiz açılışta da görünsün
    diye service worker sayfayı devralınca bir kez onun üstünden istenir (tarayıcının kendi önbelleğinden gelir). */
export function anaGorseliSakla(): void {
  navigator.serviceWorker.addEventListener(
    'controllerchange',
    () => {
      const adres = document.querySelector<HTMLImageElement>('.bg__img')?.currentSrc;
      if (adres) void fetch(adres).catch(() => undefined);
    },
    { once: true },
  );
}
