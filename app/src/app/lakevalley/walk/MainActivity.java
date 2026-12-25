package app.lakevalley.walk;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.content.ContentResolver;
import android.content.ContentValues;
import android.graphics.Bitmap;
import android.graphics.Color;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.provider.MediaStore;
import android.util.Base64;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.ValueCallback;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.OutputStream;
import java.util.HashMap;
import java.util.Map;

/** One full-screen page served from the app's own files. No network, no permissions. */
public class MainActivity extends Activity {
    private FrameLayout root;
    private WebView web;
    private int crashes;
    private Engine engine;
    private View window;

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        if (Build.VERSION.SDK_INT >= 28) try { // draw under the camera cut-out too
            WindowManager.LayoutParams p = getWindow().getAttributes();
            WindowManager.LayoutParams.class.getField("layoutInDisplayCutoutMode").setInt(p, 1);
            getWindow().setAttributes(p);
        } catch (Exception ignored) { }
        root = new FrameLayout(this);
        root.setBackgroundColor(Color.rgb(0x13, 0x21, 0x1d));
        setContentView(root);
        start();
    }

    /** The valley's window lies underneath; the page with the buttons is see-through on top of it. */
    private void start() {
        engine = new Engine(this);
        if (engine.usesWindow()) {
            window = engine.view();
            root.addView(window, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        }
        open("");
    }
    /** After another way of drawing was chosen. */
    private void restart() {
        if (web != null) { root.removeView(web); web.destroy(); web = null; }
        if (window != null) { root.removeView(window); window = null; }
        crashes = 0;
        engine.close(new Runnable() { @Override public void run() { runOnUiThread(new Runnable() { @Override public void run() { if (!isDestroyed()) start(); } }); } });
    }

    @SuppressLint({"SetJavaScriptEnabled", "AddJavascriptInterface"})
    private void open(String how) {
        web = new WebView(this);
        web.setBackgroundColor(window != null ? Color.TRANSPARENT : Color.rgb(0x13, 0x21, 0x1d));
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);
        web.setVerticalScrollBarEnabled(false);
        web.setHorizontalScrollBarEnabled(false);
        web.setLongClickable(false);
        web.setHapticFeedbackEnabled(false);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setTextZoom(100);
        s.setSupportZoom(false);
        s.setUseWideViewPort(true);
        web.setWebViewClient(new Files());
        web.addJavascriptInterface(new Bridge(), "LakeApp");
        root.addView(web, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        web.loadUrl(Assets.HOME + how);
    }

    private final class Files extends WebViewClient {
        @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
            Uri u = r.getUrl();
            if ("data".equals(u.getScheme()) || "blob".equals(u.getScheme())) return null;
            String f = Assets.file(u.getScheme(), u.getHost(), u.getPath());
            Map<String, String> h = new HashMap<String, String>();
            if (f != null) try {
                String m = Assets.mime(f);
                h.put("Cache-Control", "no-store");
                return new WebResourceResponse(m, Assets.text(m) ? "utf-8" : null, 200, "OK", h, getAssets().open(f));
            } catch (IOException missing) { }
            return new WebResourceResponse("text/plain", "utf-8", 404, "Not Found", h, new ByteArrayInputStream(new byte[0]));
        }
        // from API 24 on; newer than the platform file used for building
        public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) { return !Assets.HOST.equals(r.getUrl().getHost()); }
        /** The page's process ran out of memory or crashed: start it again, lighter, where the walk stopped. */
        public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) {
            if (v != web) return true;
            root.removeView(web);
            web.destroy();
            web = null;
            if (++crashes > 3) { finish(); return true; }
            open("?light=" + crashes);
            return true;
        }
    }

    /** What the page may ask of the phone. */
    private final class Bridge {
        // drawing with Vulkan: see Engine
        @JavascriptInterface public String vkMode() { return engine.mode(); }
        @JavascriptInterface public String vkNote() { return engine.takeNote(); }
        @JavascriptInterface public String vkOpen() { return engine.open(); }
        @JavascriptInterface public void vkLoad() { engine.load(); }
        @JavascriptInterface public String vkState() { return engine.state(); }
        @JavascriptInterface public String vkName() { return Native.name(); }
        @JavascriptInterface public void vkFail() { engine.failed(); }
        @JavascriptInterface public void vkSize(int w, int h, boolean still, String level) {
            String[] s = level.split(",");
            float[] l = new float[s.length];
            for (int i = 0; i < l.length; i++) l[i] = Float.parseFloat(s[i]);
            photoW = w;
            photoH = h;
            Native.size(w, h, still, l);
        }
        @JavascriptInterface public float vkFrame(String numbers) { return engine.frame(numbers); }
        @JavascriptInterface public void vkPick(String mode) {
            engine.choose(mode);
            runOnUiThread(new Runnable() { @Override public void run() { restart(); } });
        }
        private int photoW, photoH;
        /** Saves the still picture and answers "1" (saved) or "0", followed by a JPEG to show. */
        @JavascriptInterface public String vkPhoto() {
            Bitmap m = engine.photo(photoW, photoH);
            if (m == null) return "";
            ByteArrayOutputStream o = new ByteArrayOutputStream();
            m.compress(Bitmap.CompressFormat.JPEG, 94, o);
            byte[] full = o.toByteArray();
            boolean ok = store(full);
            float k = Math.min(1, 1600f / Math.max(m.getWidth(), m.getHeight()));
            Bitmap s = Bitmap.createScaledBitmap(m, Math.max(1, Math.round(m.getWidth() * k)), Math.max(1, Math.round(m.getHeight() * k)), true);
            o.reset();
            s.compress(Bitmap.CompressFormat.JPEG, 90, o);
            return (ok ? "1" : "0") + Base64.encodeToString(o.toByteArray(), Base64.NO_WRAP);
        }
        @JavascriptInterface public boolean canSave() { return Build.VERSION.SDK_INT >= 29; }
        /** Puts a JPEG into the Pictures album; needs no permission since Android 10. */
        @JavascriptInterface public boolean savePhoto(String base64) { return store(Base64.decode(base64, Base64.DEFAULT)); }
        private boolean store(byte[] b) {
            if (!canSave()) return false;
            Uri u = null;
            ContentResolver c = getContentResolver();
            try {
                ContentValues v = new ContentValues();
                v.put(MediaStore.MediaColumns.DISPLAY_NAME, "valley-" + System.currentTimeMillis() + ".jpg");
                v.put(MediaStore.MediaColumns.MIME_TYPE, "image/jpeg");
                v.put("relative_path", "Pictures/湖边山谷");
                v.put("is_pending", 1);
                u = c.insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, v);
                OutputStream o = c.openOutputStream(u);
                try { o.write(b); } finally { o.close(); }
                v.clear();
                v.put("is_pending", 0);
                c.update(u, v, null, null);
                return true;
            } catch (Exception e) {
                if (u != null) try { c.delete(u, null, null); } catch (Exception ignored) { }
                return false;
            }
        }
    }

    private void hideBars() {
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
            | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
    }
    @Override public void onWindowFocusChanged(boolean has) { super.onWindowFocusChanged(has); if (has) hideBars(); }
    @Override protected void onResume() { super.onResume(); hideBars(); engine.resumed(); if (web != null) { web.onResume(); web.resumeTimers(); } }
    @Override protected void onPause() { engine.paused(); if (web != null) { web.onPause(); web.pauseTimers(); } super.onPause(); }
    @Override protected void onDestroy() { if (web != null) { root.removeView(web); web.destroy(); web = null; } engine.close(null); super.onDestroy(); }
    /** Back closes a panel first; with nothing open the app steps into the background and keeps its place. */
    @Override public void onBackPressed() {
        if (web == null) { finish(); return; }
        web.evaluateJavascript("!!(window.LV&&LV.back&&LV.back())", new ValueCallback<String>() {
            @Override public void onReceiveValue(String v) { if (!"true".equals(v)) moveTaskToBack(true); }
        });
    }
}
