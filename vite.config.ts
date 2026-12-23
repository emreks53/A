/// <reference types="vitest/config" />
import { defineConfig } from 'vite';
import { VitePWA } from 'vite-plugin-pwa';
import { kitaplarEklentisi } from './vite/kitaplar.ts';
import { okuVideolar } from './vite/oku-videolar.ts';

export default defineConfig({
  // Göreli taban: aynı derleme GitHub Pages alt yolunda (/A/) ve Capacitor içinde çalışır.
  base: './',
  test: {
    include: ['src/**/*.test.ts', 'vite/**/*.test.ts'],
  },
  build: {
    target: 'es2020',
    assetsInlineLimit: 0,
  },
  plugins: [
    okuVideolar(),
    kitaplarEklentisi(),
    VitePWA({
      registerType: 'autoUpdate',
      injectRegister: false,
      // (kurulum simgelerini ve bağlantı önizleme görselini yalnız işletim sistemi ve mesajlaşma uygulamaları ister)
      includeManifestIcons: false,
      manifest: {
        name: 'Nur-u Hakikat',
        short_name: 'Nur-u Hakikat',
        description: 'Güneşten daha parlak ve cennet gibi güzel ve saadet-i ebediye gibi şirin hakikatler.',
        lang: 'tr',
        dir: 'ltr',
        display: 'standalone',
        orientation: 'portrait',
        start_url: './',
        scope: './',
        theme_color: '#5AA2EC',
        background_color: '#FCC805',
        icons: [
          { src: 'icons/icon-192.png', sizes: '192x192', type: 'image/png', purpose: 'any' },
          { src: 'icons/icon-512.png', sizes: '512x512', type: 'image/png', purpose: 'any' },
          { src: 'icons/icon-maskable-512.png', sizes: '512x512', type: 'image/png', purpose: 'maskable' },
        ],
      },
      workbox: {
        // Yeni sürüm iner inmez etkinleşir (yoksa sayfa yenilense de site bütün sekmelerde kapanana kadar eski sürüm
        // gelirdi); ekrana ne zaman geleceğine src/surum.ts karar verir. İlk ziyarette de sayfayı hemen devralır.
        skipWaiting: true,
        clientsClaim: true,
        // Arka plan görsellerinin yalnızca tarayıcının seçtiği sürümü indirilir; onlar çalışma anında önbelleğe alınır.
        // Videolar (videolar/*.mp4) büyük olduğu için önbelleğe alınmaz, akarak oynar. Kenz kartlarının küçük
        // görselleri (videolar/*-kart.webp) baştan iner: Kenz internetsiz de eksiksiz açılır.
        globPatterns: ['**/*.{html,js,css,woff2,svg,ico,png,webp}', 'metinler.json'],
        // Kitap PDF'leri, okuyucunun (pdf.js) dosyaları ve yalnız okuyucunun yazı tipi bir kitap açılınca indirilir.
        globIgnores: [
          '**/bg-*',
          '**/kitaplar/**',
          '**/pdfjs/**',
          '**/assets/pdf-*',
          '**/assets/pdf.worker*',
          '**/assets/okuyucu-*',
          '**/assets/tinos-*',
          '**/icons/icon-*',
          '**/icons/apple-touch-icon.png',
          '**/og-image.png',
          '**/404.html',
        ],
        // Uygulama yalnız kendi adresinde (/A/, arkasında ?… olsa da) internetsiz açılır: paylaşım sayfaları (v/<id>/)
        // kendi önizleme etiketleriyle, yanlış adresler 404.html ile gelir
        navigateFallback: 'index.html',
        navigateFallbackAllowlist: [/^\/(?:[^/]+\/)?(?:index\.html)?(?:\?.*)?$/],
        runtimeCaching: [
          {
            urlPattern: ({ url }) => /\/bg-[\w-]+\.(?:avif|webp|jpg)$/.test(url.pathname),
            handler: 'CacheFirst',
            options: {
              cacheName: 'nuruhakikat-arka-plan',
              expiration: { maxEntries: 8 },
              // İnternetsizken telefon yan çevrilirse o oranın görseli inmemiş olabilir: eldeki görsel gösterilir
              plugins: [
                {
                  handlerDidError: async () => {
                    const onbellek = await caches.open('nuruhakikat-arka-plan');
                    const [ilk] = await onbellek.keys();
                    return ilk && onbellek.match(ilk);
                  },
                },
              ],
            },
          },
          {
            urlPattern: ({ url }) => /\/(?:pdfjs\/|assets\/(?:pdf|okuyucu)[\w.-]*\.m?js$|assets\/tinos-)/.test(url.pathname),
            handler: 'CacheFirst',
            options: {
              cacheName: 'nuruhakikat-okuyucu',
              expiration: { maxEntries: 200 },
            },
          },
          {
            // Saklanan kapak hemen görünür, yenisi arkadan alınır: aynı adla değiştirilen videonun kapağı eski kalmaz.
            // (Birkaç saniye sonra: yavaş ağda videonun başlamasını geciktirmesin)
            urlPattern: ({ url }) => /\/videolar\/[\w-]+\.jpg$/.test(url.pathname),
            handler: 'StaleWhileRevalidate',
            options: {
              cacheName: 'nuruhakikat-kapaklar',
              expiration: { maxEntries: 120 },
              plugins: [
                {
                  requestWillFetch: async ({ request }) => {
                    if (await caches.match(request)) await new Promise((r) => setTimeout(r, 4000));
                    return request;
                  },
                },
              ],
            },
          },
        ],
      },
    }),
  ],
});
