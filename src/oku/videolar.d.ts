declare module 'virtual:oku-videolar' {
  export const site: string;
  export const videolar: import('./ortak').Video[];
  /** Akış her açılışta karışık sırayla mı gösterilir (uçtan uca denemelerde sabit sıra) */
  export const karistir: boolean;
}

declare module 'virtual:oku-metinler' {
  /** Videoların okunan metinleri (Kenz'deki arama; ayrı parça olarak, gerekince yüklenir) */
  export const metinler: import('./ortak').Metinler;
}
