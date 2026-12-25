package app.lakevalley.walk;

import java.nio.ByteBuffer;

/** The door to the renderer written in C (native/app.c). */
final class Native {
    interface Reader { ByteBuffer picture(int i); }
    static volatile Reader reader;
    private static int have; // 0 not tried, 1 there, 2 not for this phone
    private Native() { }
    static synchronized boolean have() {
        if (have == 0) try { System.loadLibrary("valley"); have = 1; } catch (Throwable missing) { have = 2; }
        return have == 1;
    }
    /** Called from C while loading: one sheet as RGBA, valid until the next call. */
    static ByteBuffer picture(int i) { return reader.picture(i); }

    static native String open(boolean rays, String cache);
    static native boolean load(ByteBuffer[] files, int threads);
    static native float progress();
    static native int state();
    static native int shown();
    static native String reason();
    static native String name();
    static native void surface(Object surface);
    static native void size(int w, int h, boolean still, float[] level);
    static native float frame(String numbers);
    static native ByteBuffer still();
    static native void close();
}
