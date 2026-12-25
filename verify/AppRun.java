package app.lakevalley.walk;
// Runs the phone's C side off the phone: same calls as MainActivity, a window without a screen, the numbers from verify/vk_msg.mjs.
import java.io.*;import java.nio.*;import java.nio.file.*;import java.util.*;
public class AppRun {
    static ByteBuffer rd(String f) throws IOException { byte[] b = Files.readAllBytes(Paths.get(f)); ByteBuffer d = ByteBuffer.allocateDirect(b.length + 1).order(ByteOrder.nativeOrder()); d.put(b); d.flip(); return d.slice(); }
    static final String[] PIC = "ground0_a ground1_a ground2_a ground3_a ground0_n ground1_n ground2_n ground3_n craft_a craft_n leaf_a leaf_n foliage_a foliage_n imp_a imp_n".split(" ");
    static float[] M; static int W, H, NL, N; static float[] lv; static List<String> frames = new ArrayList<>();
    static void msg(String f) throws IOException { ByteBuffer b = rd(f).order(ByteOrder.nativeOrder()); FloatBuffer q = b.asFloatBuffer(); W = (int) q.get(); H = (int) q.get(); NL = (int) q.get(); N = (int) q.get(); lv = new float[NL]; q.get(lv); frames.clear();
        for (int i = 0; i < N; i++) { int n = (int) q.get(); float[] a = new float[n]; q.get(a); ByteBuffer o = ByteBuffer.allocate(n * 4).order(ByteOrder.LITTLE_ENDIAN); for (float x : a) o.putFloat(x); frames.add(Base64.getEncoder().encodeToString(o.array())); } }
    static void ppm(ByteBuffer p, int w, int h, String f) throws IOException { byte[] o = new byte[w * h * 3]; for (int i = 0; i < w * h; i++) for (int k = 0; k < 3; k++) o[i * 3 + k] = p.get(i * 4 + k); try (OutputStream s = new FileOutputStream(f)) { s.write(("P6 " + w + " " + h + " 255\n").getBytes()); s.write(o); } }
    static void ok(boolean b, String s) { System.out.println((b ? "ok   " : "FAIL ") + s); if (!b) bad++; } static int bad;
    static boolean start(boolean hw, String cache) throws Exception { String r = Native.open(hw, cache); if (!r.isEmpty()) { System.out.println("open: " + r); return false; } ByteBuffer[] f = { rd("data/terrain.json"), rd("data/water.json"), rd("data/models.json"), rd("data/twigs.json"), rd("data/volumes.json"), rd("data/place.json"), rd("data/native.bin"), rd("build/shaders.bin") }; long t = System.nanoTime(); boolean g = Native.load(f, 4); System.out.printf("loaded in %d ms, %s%n", (System.nanoTime() - t) / 1000000, Native.name()); return g; }
    public static void main(String[] a) throws Exception { System.load(new File("build/libvalley.so").getAbsolutePath()); final ByteBuffer[] last = new ByteBuffer[1]; Native.reader = i -> { try { return last[0] = rd("build/raw/" + PIC[i]); } catch (IOException e) { return null; } };
        boolean hw = a.length > 1 && a[1].equals("hw"); msg(a[0]); String cache = "/tmp/pipes.bin"; new File(cache).delete();
        Object win = new Object(); Native.surface(win); // the window may come before loading ends
        ok(start(hw, cache), "loads"); ok(Native.state() == 2, "ready"); ok(new File(cache).length() > 12, "pipelines are kept on disk");
        Native.size(W, H, false, lv); for (String s : frames) ok(Native.frame(s) >= 0, "frame"); for (int i = 0; i < 80 && Native.shown() < 2; i++) Thread.sleep(100);
        Native.surface(null); int s0 = Native.shown(); ok(s0 >= 2, "pictures shown: " + s0); ok(Native.frame(frames.get(1)) >= 0, "a frame without a window does no harm"); Native.surface(win); Native.frame(frames.get(1)); Thread.sleep(900); ok(Native.shown() > s0, "drawing goes on in a new window: " + Native.shown());
        Native.size(W * 3 / 4, H, false, lv); Native.frame(frames.get(1)); Native.size(W, H, false, lv); Native.frame(frames.get(1));
        Native.size(W, H, true, lv); for (String s : frames) Native.frame(s); ByteBuffer p = Native.still(); ok(p != null && p.capacity() == W * H * 4, "still picture"); if (p != null) ppm(p, W, H, "/tmp/app.ppm");
        Native.size(W, H, false, lv); for (String s : frames) Native.frame(s); Native.close(); ok(Native.state() == 0, "closed"); ok(Native.frame(frames.get(0)) < 0, "frames after closing are refused");
        ok(start(hw, cache), "opens a second time"); Native.size(W, H, false, lv); for (String s : frames) Native.frame(s); Native.close(); byte[] junk = Files.readAllBytes(Paths.get(cache)); junk[junk.length / 2] ^= 5; Files.write(Paths.get(cache), junk); ok(start(hw, cache), "opens with a damaged cache"); Native.close(); Native.surface(null);
        Native.reader = i -> null; ok(!start(hw, cache) && Native.state() == 3, "a missing picture is reported: " + Native.reason()); Native.close(); System.out.println(bad == 0 ? "all good" : bad + " failed"); System.exit(bad == 0 ? 0 : 1); }
}
