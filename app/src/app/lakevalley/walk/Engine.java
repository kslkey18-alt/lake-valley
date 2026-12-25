package app.lakevalley.walk;

import android.app.Activity;
import android.content.Context;
import android.content.SharedPreferences;
import android.content.res.AssetManager;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.os.Build;
import android.view.Surface;
import android.view.SurfaceHolder;
import android.view.SurfaceView;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.util.ArrayDeque;
import java.util.concurrent.Callable;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;

/** Draws with Vulkan underneath the page, and remembers which way of drawing works on this phone. */
final class Engine implements SurfaceHolder.Callback {
    /** From the best to the one that always worked: ray tracing hardware, plain Vulkan, the page's own WebGL. */
    static final String[] MODE = {"rays", "plain", "web"};
    private static final String[] PICTURES = {"ground0_a.webp", "ground1_a.webp", "ground2_a.webp", "ground3_a.webp", "ground0_n.jpg", "ground1_n.jpg", "ground2_n.jpg", "ground3_n.jpg",
        "craft_a.webp", "craft_n.jpg", "leaf_a.webp", "leaf_n.jpg", "foliage_a.webp", "foliage_n.jpg", "imp_a.webp", "imp_n.jpg"};
    private static final String[] FILES = {"terrain.json", "water.json", "models.json", "twigs.json", "volumes.json", "place.json", "native.bin", "shaders.bin"};
    private static final Object GATE = new Object();
    private final Activity activity;
    private final SharedPreferences prefs;
    private int level;
    private String note = "";
    private boolean proven;
    private volatile boolean loading;
    private volatile Surface surface;

    Engine(Activity a) {
        activity = a;
        prefs = a.getSharedPreferences("engine", Context.MODE_PRIVATE);
        int v = version();
        if (prefs.getInt("version", 0) != v) prefs.edit().putInt("version", v).putInt("step", 0).putInt("tries", 0).putBoolean("trying", false).commit();
        int step = prefs.getInt("step", 0);
        level = Math.max(pick(), step);
        // the last run ended while Vulkan was starting or drawing: take the next, safer way
        if ((prefs.getBoolean("trying", false) || prefs.getInt("tries", 0) >= 3) && level < 2) {
            level++;
            prefs.edit().putInt("step", level).putInt("tries", 0).putBoolean("trying", false).commit();
            note = level == 1 ? "上次没能用硬件光追打开，这次换成普通的 Vulkan" : "上次没能用 Vulkan 打开，这次换成网页引擎";
        }
        if (Build.VERSION.SDK_INT < 28 || !Native.have()) level = 2;
    }
    private int version() { try { return activity.getPackageManager().getPackageInfo(activity.getPackageName(), 0).versionCode; } catch (Exception e) { return -1; } }
    private int pick() { return Math.max(0, Math.min(2, prefs.getInt("pick", 0))); }
    boolean usesWindow() { return level < 2; }
    /** "" on phones that this Vulkan renderer was not built for. */
    String mode() { return Build.VERSION.SDK_INT >= 28 && Native.have() ? MODE[level] : ""; }
    String takeNote() { String n = note; note = ""; return n; }

    // ---- called by the page (never on the main thread)
    /** "" when Vulkan is ready to load, otherwise why the page has to draw by itself. */
    String open() { synchronized (GATE) { return open1(); } }
    private String open1() {
        if (level > 1) return "web";
        if (Native.state() == 3) Native.close();
        prefs.edit().putBoolean("trying", true).putInt("tries", prefs.getInt("tries", 0) + 1).commit();
        proven = false;
        String why = Native.open(level == 0, activity.getCacheDir() + "/pipelines.bin");
        if (!why.isEmpty()) { settle(2, "这台手机的显卡驱动不支持所需的 Vulkan 功能，已换成网页引擎"); return why; }
        return "";
    }
    synchronized void load() {
        if (loading || Native.state() != 1) return;
        loading = true;
        new Thread(new Runnable() { @Override public void run() {
            final Pictures p = new Pictures(activity.getAssets());
            try {
                ByteBuffer[] f = new ByteBuffer[FILES.length];
                for (int i = 0; i < f.length; i++) f[i] = read(activity.getAssets(), FILES[i]);
                Native.reader = p;
                Native.load(f, Math.max(2, Math.min(6, Runtime.getRuntime().availableProcessors() - 2)));
            } catch (Exception e) { broken = true; } catch (OutOfMemoryError e) { broken = true; } finally { Native.reader = null; p.close(); loading = false; }
        } }, "valley-load").start();
    }
    private volatile boolean broken;
    String state() { return (broken ? 3 : Native.state()) + "|" + Native.progress(); }
    float frame(String numbers) {
        float ms = Native.frame(numbers);
        if (!proven && Native.shown() > 90) { proven = true; prefs.edit().putBoolean("trying", false).putInt("tries", 0).apply(); }
        return ms;
    }
    /** Loading or drawing failed in an orderly way: next time the next way down. */
    void failed() { synchronized (GATE) { broken = false; settle(Math.min(2, level + 1), level == 0 ? "硬件光追没能打开，已换成普通的 Vulkan" : "Vulkan 没能打开，已换成网页引擎"); Native.close(); } }
    private void settle(int to, String why) { level = to; note = why; prefs.edit().putInt("step", to).putInt("tries", 0).putBoolean("trying", false).commit(); }
    synchronized void choose(String m) {
        int k = 0;
        for (int i = 0; i < 3; i++) if (MODE[i].equals(m)) k = i;
        prefs.edit().putInt("pick", k).putInt("step", 0).putInt("tries", 0).putBoolean("trying", false).commit();
    }
    /** The still picture just drawn, or null. */
    Bitmap photo(int w, int h) {
        ByteBuffer b = Native.still();
        if (b == null || b.capacity() < w * h * 4) return null;
        Bitmap m = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888);
        m.copyPixelsFromBuffer(b);
        m.setHasAlpha(false);
        return m;
    }

    // ---- the window and the app's comings and goings
    SurfaceView view() {
        SurfaceView v = new SurfaceView(activity);
        v.getHolder().addCallback(this);
        return v;
    }
    @Override public void surfaceCreated(SurfaceHolder h) { }
    @Override public void surfaceChanged(SurfaceHolder h, int format, int w, int hgt) {
        surface = h.getSurface();
        // sixty pictures a second are enough; a faster screen would only warm the phone
        if (Build.VERSION.SDK_INT >= 30) try { Surface.class.getMethod("setFrameRate", float.class, int.class).invoke(surface, 60f, 0); } catch (Exception ignored) { }
        Native.surface(surface);
    }
    @Override public void surfaceDestroyed(SurfaceHolder h) { surface = null; Native.surface(null); }
    void paused() { if (Native.have() && level < 2 && Native.shown() > 0) prefs.edit().putBoolean("trying", false).putInt("tries", 0).commit(); else prefs.edit().putBoolean("trying", false).commit(); }
    void resumed() { if (level < 2 && !proven && (loading || Native.state() == 2)) prefs.edit().putBoolean("trying", true).commit(); }
    /** Gives everything back, off the main thread, then runs what comes after. */
    void close(final Runnable then) {
        new Thread(new Runnable() { @Override public void run() {
            synchronized (GATE) { if (Native.have()) Native.close(); }
            if (then != null) then.run();
        } }, "valley-close").start();
    }

    // ---- files
    static ByteBuffer read(AssetManager a, String f) throws IOException {
        InputStream s = a.open("www/data/" + f);
        try {
            ByteArrayOutputStream o = new ByteArrayOutputStream(Math.max(1 << 16, s.available()));
            byte[] t = new byte[1 << 16];
            for (int n; (n = s.read(t)) > 0; ) o.write(t, 0, n);
            ByteBuffer b = ByteBuffer.allocateDirect(o.size()).order(ByteOrder.nativeOrder());
            b.put(o.toByteArray());
            b.flip();
            return b;
        } finally { s.close(); }
    }
    /** Unpacks the sheets a few ahead of the renderer, on several cores. */
    private static final class Pictures implements Native.Reader {
        private final ExecutorService pool = Executors.newFixedThreadPool(3);
        private final ArrayDeque<Future<ByteBuffer>> ahead = new ArrayDeque<Future<ByteBuffer>>();
        private final AssetManager assets;
        private int next, asked;
        Pictures(AssetManager a) { assets = a; more(); }
        private void more() {
            while (next < PICTURES.length && ahead.size() < 3) {
                final String f = PICTURES[next++];
                ahead.add(pool.submit(new Callable<ByteBuffer>() { @Override public ByteBuffer call() throws Exception { return unpack(assets, f); } }));
            }
        }
        @Override public ByteBuffer picture(int i) {
            if (i != asked++) throw new IllegalStateException("order");
            try { ByteBuffer b = ahead.poll().get(); more(); return b; } catch (Exception e) { return null; }
        }
        void close() { pool.shutdownNow(); }
    }
    static ByteBuffer unpack(AssetManager a, String f) throws IOException {
        BitmapFactory.Options o = new BitmapFactory.Options();
        o.inPremultiplied = false; // what is hidden behind alpha matters: it keeps leaf edges green
        o.inScaled = false;
        o.inPreferredConfig = Bitmap.Config.ARGB_8888;
        InputStream s = a.open("www/data/" + f);
        try {
            Bitmap b = BitmapFactory.decodeStream(s, null, o);
            if (b == null) throw new IOException(f);
            ByteBuffer d = ByteBuffer.allocateDirect(b.getWidth() * b.getHeight() * 4);
            b.copyPixelsToBuffer(d);
            b.recycle();
            d.rewind();
            return d;
        } finally { s.close(); }
    }
}
