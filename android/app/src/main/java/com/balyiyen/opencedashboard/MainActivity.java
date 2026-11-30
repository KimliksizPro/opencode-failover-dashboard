package com.balyiyen.opencedashboard;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Context;
import android.content.SharedPreferences;
import android.os.Bundle;
import android.text.InputType;
import android.view.Menu;
import android.view.MenuItem;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.EditText;

/** PC'de calisan OpenCode panelini telefonunda tam ekran acan minimal WebView uygulamasi. */
public class MainActivity extends Activity {
    private static final String PREFS = "ocd";
    private static final String KEY_URL = "url";
    private static final String DEFAULT_URL = "http://192.168.1.130:8089";

    private WebView web;
    private SharedPreferences prefs;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        prefs = getSharedPreferences(PREFS, Context.MODE_PRIVATE);
        web = new WebView(this);
        setContentView(web);

        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setLoadWithOverviewMode(true);
        s.setUseWideViewPort(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setDatabaseEnabled(true);
        web.setWebViewClient(new WebViewClient());
        web.setWebChromeClient(new WebChromeClient());

        String url = prefs.getString(KEY_URL, "");
        if (url.isEmpty()) {
            askUrl(DEFAULT_URL, true);
        } else {
            web.loadUrl(url);
        }
    }

    private void askUrl(String current, boolean first) {
        final EditText input = new EditText(this);
        input.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_URI);
        input.setText(current);
        new AlertDialog.Builder(this)
                .setTitle(first ? "OpenCode panel adresi" : "Adresi degistir")
                .setMessage("PC'de dashboard acik olmali. Ornek: http://192.168.1.130:8089")
                .setView(input)
                .setCancelable(!first)
                .setPositiveButton("Baglan", (dialog, which) -> {
                    String u = input.getText().toString().trim();
                    if (!u.startsWith("http://") && !u.startsWith("https://")) {
                        u = "http://" + u;
                    }
                    prefs.edit().putString(KEY_URL, u).apply();
                    web.loadUrl(u);
                })
                .show();
    }

    @Override
    public boolean onCreateOptionsMenu(Menu menu) {
        menu.add(0, 1, 0, "Adres");
        return true;
    }

    @Override
    public boolean onOptionsItemSelected(MenuItem item) {
        askUrl(prefs.getString(KEY_URL, DEFAULT_URL), false);
        return true;
    }

    @Override
    public void onBackPressed() {
        if (web.canGoBack()) {
            web.goBack();
        } else {
            super.onBackPressed();
        }
    }
}
