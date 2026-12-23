package com.nuruhakikat.app;

import android.os.Bundle;
import android.webkit.WebSettings;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        // WebView telefonun yazı boyu ayarını yalnız yazılara uygular, resimlere ve kutulara uygulamaz: %15'ten çok
        // büyüyünce Güneş'teki levhanın yazısı levhadan taşar. Yazılar en çok %10 büyür.
        if (getBridge() == null) return;
        WebSettings ayarlar = getBridge().getWebView().getSettings();
        ayarlar.setTextZoom(Math.min(ayarlar.getTextZoom(), 110));
    }
}
