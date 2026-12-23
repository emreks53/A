/**
 * Android Chrome, kendimizin izlediği hızlı bir çekişi de (Oku'dan sağa çekip çıkma, çizgide sarma) parmak kalkınca
 * görünmeyen bir kaydırma sayıp sürdürür; yaklaşık bir saniye boyunca gelen ilk dokunuş yalnız onu durdurur, düğmeye
 * ulaşmaz. Çekişin touchmove'u engellenince bu başlamaz. Karar ilk touchmove'da verilmeli: tarayıcı 8 pikselde
 * kaydırmaya başlar, ondan sonraki touchmove'lar artık engellenemez. Safari'de böyle bir şey yoktur; orada ilk küçük
 * titremeyi engellemek dikey kaydırmayı bozabilir, bu yüzden yalnız Android'de.
 */
const ANDROID = /android/i.test(navigator.userAgent);

/** bizim: çekiş başladı; bizimOlacak: ilk harekete (dx, dy) bakınca çekiş olacak */
export function firlatmayiOnle(kok: HTMLElement, bizim: () => boolean, bizimOlacak: (dx: number, dy: number) => boolean): void {
  if (!ANDROID) return;
  let x = 0;
  let y = 0;
  kok.addEventListener('touchstart', (e) => ({ clientX: x, clientY: y } = e.touches[0]), { passive: true });
  kok.addEventListener(
    'touchmove',
    (e) => {
      const { clientX, clientY } = e.touches[0];
      if (e.cancelable && e.touches.length === 1 && (bizim() || bizimOlacak(clientX - x, clientY - y))) e.preventDefault();
    },
    { passive: false },
  );
}
