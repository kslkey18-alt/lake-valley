package app.lakevalley.walk;
/** Which packed file answers an address, and as what type. Plain Java, so that it can be tested off the phone. */
final class Assets {
    static final String HOST = "appassets.androidplatform.net", HOME = "https://" + HOST + "/index.html";
    private Assets() {}
    /** Path inside assets/, or null when the address is not one of the app's own files. */
    static String file(String scheme, String host, String path) {
        if (!"https".equals(scheme) || !HOST.equals(host) || path == null) return null;
        String p = path.equals("/") ? "/index.html" : path;
        if (!p.startsWith("/") || p.contains("..") || p.contains("//") || p.endsWith("/")) return null;
        return "www" + p;
    }
    static String mime(String f) {
        String e = f.substring(f.lastIndexOf('.') + 1);
        if (e.equals("html")) return "text/html";
        if (e.equals("js")) return "text/javascript";
        if (e.equals("css")) return "text/css";
        if (e.equals("json")) return "application/json";
        if (e.equals("webp")) return "image/webp";
        if (e.equals("jpg")) return "image/jpeg";
        if (e.equals("png")) return "image/png";
        if (e.equals("woff2")) return "font/woff2";
        return e.equals("txt") ? "text/plain" : "application/octet-stream";
    }
    static boolean text(String mime) { return mime.startsWith("text/") || mime.equals("application/json"); }
}
