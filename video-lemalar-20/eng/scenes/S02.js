// S02 (5.95–9.55) "yani Firakın bir saniyesi, bir sene kadar uzundur"
// GECE, serin lacivert: yolcu küçük, sönük bir ateşin yanında yalnız oturur; karşısındaki kilim BOŞ (arkadaş yok).
// Ön planda sol-ortada büyük pirinç kum saati kumda durur (odak); kum AKMIYOR (zaman donmuş gibi).
// Olaylar: 5.95 kesme · 7.45 boyundan TEK bir kum tanesi kopar ve aşırı ağır çekimde düşer, sahne sonuna dek süzülür (pop).
// Döngüler: kor ve duman, yıldız pırıltısı, sürüklenen sis, akan kum tülü/taneleri, ot salınımı, nefes.
// Kamera: kum saatine yavaş itme (z 1.00→1.16) + kum saatine doğru sola kayma + hafif iniş (asla yukarı değil).
// Alt yarı (lib_G1.drawCamp): kum saatinin tepesinin gölge yüzü (mananın zemini) + ay ışıklı ön yamaç (sağda) + gölgede yamaç (solda) + ot/agave.
'use strict';
const C = require('../core');
const G = require('./lib_G1');

const T0 = 5.95, DUR = 3.6;
const T = { grain: 7.45 };
function camAt(lt) {
  const u = lt / DUR;   // sabit hız (kesmeden kesmeye kamera durmaz): sola kayma + itme + hafif iniş
  return new C.Cam(C.lerp(602, 442, u), C.lerp(950, 1028, u), C.lerp(1.0, 1.16, u));
}
function draw(ctx, t, lt) {
  const cam = camAt(lt);
  // tek tane: 7.45'te boyundan kopar; çok ağır iner (sahne sonunda ~34 birim)
  const gt = t - T.grain;
  // boyunda asılı tane baştan beri orada (sönük); 7.45'te kopar, ışığı yakalayıp çok ağır iner
  // düşüş: sıfır hızdan yumuşakça başlar, çok düşük bir son hıza (12 birim/sn) ulaşır → ağır çekim, askıda süzülme
  const fall = gt => 12 * (gt - 0.45 * (1 - Math.exp(-gt / 0.45)));
  const grain = gt < 0 ? { k: 0.5, y: -0.4 } : { k: 0.5 + 0.5 * C.ss(gt / 0.5), y: -0.4 + fall(gt) };
  G.drawCamp(ctx, cam, lt, {
    warm: 0, fireK: 0.24,
    hg: { fA: 0.46, fB: 0.26, crater: 0.06, cone: 0.85, stream: 0, grain },
    yolcu: { headTilt: 0.3, bow: 0.11 },   // başı ve omuzları eğik: yalnızlık
    friend: null,
  });
}
module.exports = { draw, camAt, T0, events: [{ t: 5.95, k: 'cut' }, { t: 7.45, k: 'grain', sfx: 'pop' }] };
