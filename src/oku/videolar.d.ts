declare module 'virtual:oku-videolar' {
  export const site: string;
  export const videolar: import('./ortak').Video[];
  /** Akış her açılışta karışık sırayla mı gösterilir (uçtan uca denemelerde sabit sıra) */
  export const karistir: boolean;
}
