declare module 'virtual:oku-videolar' {
  export const site: string;
  export const videolar: import('./ortak').Video[];
  /** Akış her açılışta karışık sırayla mı gösterilir (uçtan uca denemelerde sabit sıra) */
  export const karistir: boolean;
}

declare module 'virtual:oku-metinler' {
  /** Videoların okunan metinlerinin adresi (JSON, ortak.ts'teki Metinler; Kenz'deki arama gerekince indirir). Kod parçası
      değildir: Safari bir kez inemeyen parçayı sayfa yenilenene kadar bir daha istemez. */
  export const adres: string;
}
