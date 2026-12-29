package app.interiorsizing;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.ContentValues;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.Insets;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Environment;
import android.os.SystemClock;
import android.provider.MediaStore;
import android.util.AtomicFile;
import android.util.Base64;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.HapticFeedbackConstants;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowInsets;
import android.webkit.JavascriptInterface;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.TextView;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicReference;

/** Shows the page in assets/index.html and gives it saving, photos, copying, files and the back button. */
public class MainActivity extends Activity {
    private static final int PICK_PHOTOS = 1;
    private static final String GALLERY = "com.sec.android.gallery3d";
    private static final long SPLASH_AFTER = 60 * 60 * 1000L; // away for more than one hour

    private static final int SPLASH_FOR = 1300;

    private LinearLayout root, splash;
    private View top, bottom;
    private WebView web;
    private ValueCallback<Uri[]> picking;
    private boolean keys, drawn; // drawn: the page is on the screen
    private long splashAt;

    /** Everything in here is backed up to the owner's Google account. See res/xml/backup.xml. */
    private File data, photos;
    private AtomicFile state;
    private SharedPreferences local; // not backed up
    private final ExecutorService writer = Executors.newSingleThreadExecutor();
    private final AtomicReference<String> waiting = new AtomicReference<>();

    @Override
    protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        data = new File(getFilesDir(), "data");
        photos = new File(data, "photos");
        photos.mkdirs();
        state = new AtomicFile(new File(data, "state.json"));
        local = getSharedPreferences("local", Context.MODE_PRIVATE);

        root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        top = new View(this);
        bottom = new View(this);
        paint(local.getString("back", "#0D0D0D"), local.getString("card", "#0D0D0D")); // last chosen colours
        root.addView(top, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0));
        root.addView(bottom, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0));
        if (Build.VERSION.SDK_INT >= 30) getWindow().setDecorFitsSystemWindows(false);
        // keep the page clear of the status bar, the Android buttons and the keyboard
        root.setOnApplyWindowInsetsListener((v, in) -> {
            int t, b;
            boolean open;
            if (Build.VERSION.SDK_INT >= 30) {
                Insets bars = in.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout());
                open = in.isVisible(WindowInsets.Type.ime());
                t = bars.top;
                b = Math.max(bars.bottom, in.getInsets(WindowInsets.Type.ime()).bottom);
                v.setPadding(bars.left, 0, bars.right, 0);
                splash.setPadding(bars.left, bars.top, bars.right, bars.bottom + dp(36));
            } else {
                t = in.getSystemWindowInsetTop();
                b = in.getSystemWindowInsetBottom();
                open = b > 160 * getResources().getDisplayMetrics().density;
            }
            height(top, t);
            height(bottom, b);
            if (open != keys) {
                keys = open;
                run("window.onKeys&&onKeys(" + open + ")");
            }
            return Build.VERSION.SDK_INT >= 30 ? WindowInsets.CONSUMED : in.consumeSystemWindowInsets();
        });
        makeSplash();
        FrameLayout all = new FrameLayout(this);
        all.addView(root);
        all.addView(splash);
        setContentView(all);
        if (due()) {
            showSplash();
            all.postOnAnimation(() -> all.post(this::start)); // the splash first, then the page behind it
        } else {
            start();
        }
    }

    private int dp(int n) {
        return Math.round(n * getResources().getDisplayMetrics().density);
    }

    private void makeSplash() {
        splash = new LinearLayout(this);
        splash.setOrientation(LinearLayout.VERTICAL);
        splash.setGravity(Gravity.CENTER);
        splash.setPadding(0, 0, 0, dp(36));
        splash.setBackgroundColor(Color.parseColor("#0D0D0D"));
        splash.setVisibility(View.GONE);
        splash.setOnClickListener(v -> {
            if (drawn) hideSplash();
        });
        ImageView logo = new ImageView(this);
        logo.setImageResource(R.drawable.splash);
        splash.addView(logo, new LinearLayout.LayoutParams(dp(170), dp(170)));
        TextView name = new TextView(this);
        name.setText(R.string.app_name);
        name.setTypeface(Typeface.create(Typeface.DEFAULT, 800, false)); // the phone's own font
        name.setTextColor(Color.WHITE);
        name.setTextSize(TypedValue.COMPLEX_UNIT_PX, dp(34));
        name.setSingleLine();
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        p.topMargin = dp(24);
        splash.addView(name, p);
    }

    private void showSplash() {
        splash.animate().cancel();
        splash.setAlpha(1);
        splash.setVisibility(View.VISIBLE);
        splashAt = SystemClock.uptimeMillis();
        if (drawn) splash.postDelayed(this::hideSplash, SPLASH_FOR);
    }

    private void hideSplash() {
        if (splash.getVisibility() == View.VISIBLE) splash.animate().alpha(0).setDuration(250).withEndAction(() -> splash.setVisibility(View.GONE));
    }

    /** The page is on the screen, so the splash may go once it has had its time. */
    private void opened() {
        if (drawn) return;
        drawn = true;
        splash.postDelayed(this::hideSplash, Math.max(0, splashAt + SPLASH_FOR - SystemClock.uptimeMillis()));
    }

    private static void height(View v, int h) {
        if (v.getLayoutParams().height == h) return;
        v.getLayoutParams().height = h;
        v.requestLayout();
    }

    private void paint(String back, String card) {
        root.setBackgroundColor(Color.parseColor(back));
        top.setBackgroundColor(Color.parseColor(back));
        bottom.setBackgroundColor(Color.parseColor(card));
    }

    private void run(String js) {
        if (web != null) web.evaluateJavascript(js, null);
    }

    @SuppressLint("SetJavaScriptEnabled")
    private void start() {
        if (isDestroyed()) return;
        web = new WebView(this);
        web.setBackgroundColor(Color.parseColor(local.getString("back", "#0D0D0D")));
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setTextZoom(100);
        web.addJavascriptInterface(new Bridge(), "IS");
        web.setWebViewClient(new WebViewClient() {
            @Override // source links open in the phone's browser
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest r) {
                if ("file".equals(r.getUrl().getScheme())) return false;
                try {
                    startActivity(new Intent(Intent.ACTION_VIEW, r.getUrl()));
                } catch (ActivityNotFoundException ignored) {
                }
                return true;
            }

            @Override
            public void onPageFinished(WebView view, String url) {
                splash.postDelayed(MainActivity.this::opened, 4000); // in case the page never answers
            }

            @Override // if the phone runs short of memory, open the page again instead of crashing
            public boolean onRenderProcessGone(WebView view, RenderProcessGoneDetail detail) {
                root.removeView(view);
                view.destroy();
                start();
                return true;
            }
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onShowFileChooser(WebView view, ValueCallback<Uri[]> done, FileChooserParams params) {
                if (picking != null) picking.onReceiveValue(null);
                picking = done;
                Intent i = photos(params.getMode() == FileChooserParams.MODE_OPEN_MULTIPLE); // Notes takes several, Colours takes one
                try {
                    startActivityForResult(i, PICK_PHOTOS);
                } catch (ActivityNotFoundException e) {
                    picking = null;
                    return false;
                }
                return true;
            }
        });
        root.addView(web, 1, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, 1));
        web.loadUrl("file:///android_asset/index.html");
    }

    /** Samsung's Gallery itself. The phone's default photo app only if Gallery isn't there. */
    private Intent photos(boolean several) {
        Intent one = new Intent(Intent.ACTION_PICK, MediaStore.Images.Media.EXTERNAL_CONTENT_URI).setType("image/*");
        Intent more = new Intent(Intent.ACTION_GET_CONTENT).setType("image/*").addCategory(Intent.CATEGORY_OPENABLE)
                .putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true);
        if (several) one.putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true);
        for (Intent i : several ? new Intent[]{more, one} : new Intent[]{one}) {
            Intent g = new Intent(i).setPackage(GALLERY);
            if (g.resolveActivity(getPackageManager()) != null) return g;
        }
        return several ? more : one;
    }

    /** Copies what was picked straight away, while the phone still lets the app read it. */
    private Uri[] copies(List<Uri> from) {
        File dir = PickProvider.folder(this);
        File[] old = dir.listFiles();
        if (old != null) for (File f : old) f.delete();
        List<Uri> out = new ArrayList<>();
        String why = "";
        for (Uri u : from) {
            File f = new File(dir, System.currentTimeMillis() + "-" + out.size() + ".img");
            try (InputStream in = getContentResolver().openInputStream(u); OutputStream o = new FileOutputStream(f)) {
                if (in == null) throw new IOException("no picture came back");
                byte[] b = new byte[65536];
                for (int n; (n = in.read(b)) > 0; ) o.write(b, 0, n);
                out.add(PickProvider.uri(f));
            } catch (Exception e) {
                why = e.getClass().getSimpleName();
            }
        }
        if (!why.isEmpty()) {
            String say = JSONObject.quote("Gallery couldn't share " + (out.isEmpty() ? "that photo" : "some photos") + " (" + why + ")");
            runOnUiThread(() -> run("toast(" + say + ")"));
        }
        return out.isEmpty() ? null : out.toArray(new Uri[0]);
    }

    @Override
    protected void onActivityResult(int request, int result, Intent i) {
        super.onActivityResult(request, result, i);
        if (request != PICK_PHOTOS || picking == null) return;
        ValueCallback<Uri[]> done = picking;
        picking = null;
        List<Uri> list = new ArrayList<>();
        if (result == RESULT_OK && i != null) {
            ClipData c = i.getClipData();
            if (c != null) for (int n = 0; n < c.getItemCount(); n++) if (c.getItemAt(n).getUri() != null) list.add(c.getItemAt(n).getUri());
            if (list.isEmpty() && i.getData() != null) list.add(i.getData());
        }
        if (list.isEmpty()) {
            done.onReceiveValue(null);
            return;
        }
        new Thread(() -> {
            Uri[] got = copies(list);
            runOnUiThread(() -> done.onReceiveValue(got));
        }).start();
    }

    @Override
    @SuppressWarnings("deprecation")
    public void onBackPressed() {
        if (web == null) {
            moveTaskToBack(true);
            return;
        }
        web.evaluateJavascript("window.onBack?onBack():'exit'", r -> {
            if (r == null || r.contains("exit")) moveTaskToBack(true);
        });
    }

    @Override
    protected void onStart() {
        super.onStart();
        if (drawn && due()) showSplash(); // onCreate takes care of a cold start
    }

    @Override
    protected void onStop() {
        super.onStop();
        local.edit().putLong("left", System.currentTimeMillis()).commit();
        finishSaving();
    }

    @Override
    protected void onDestroy() {
        if (web != null) {
            root.removeView(web);
            web.destroy();
        }
        web = null;
        writer.shutdown();
        super.onDestroy();
    }

    private boolean due() {
        long left = local.getLong("left", 0), now = System.currentTimeMillis();
        return left == 0 || now < left || now - left > SPLASH_AFTER;
    }

    private synchronized void writeState() {
        String s = waiting.getAndSet(null);
        if (s == null) return;
        FileOutputStream o = null;
        try {
            o = state.startWrite();
            o.write(s.getBytes(StandardCharsets.UTF_8));
            state.finishWrite(o);
        } catch (IOException e) {
            if (o != null) state.failWrite(o);
            waiting.compareAndSet(null, s);
        }
    }

    /** Wait for anything still being written before the phone may close the app. */
    private void finishSaving() {
        try {
            writer.submit(this::writeState).get(2, TimeUnit.SECONDS);
        } catch (Exception ignored) {
        }
    }

    /** What the page can ask the phone to do. */
    private class Bridge {
        private File photoFile(String key) {
            return new File(photos, key.replaceAll("[^a-z0-9]", "") + ".jpg");
        }

        @JavascriptInterface // the page is ready to be seen
        public void opened() {
            runOnUiThread(() -> {
                if (web == null) return;
                web.postVisualStateCallback(1, new WebView.VisualStateCallback() {
                    @Override
                    public void onComplete(long id) {
                        splash.postOnAnimation(MainActivity.this::opened);
                    }
                });
            });
        }

        @JavascriptInterface
        public String load() {
            String s = waiting.get();
            if (s != null) return s;
            try {
                return new String(state.readFully(), StandardCharsets.UTF_8);
            } catch (IOException e) {
                return null;
            }
        }

        @JavascriptInterface
        public void save(String s) {
            waiting.set(s);
            try {
                writer.execute(MainActivity.this::writeState);
            } catch (RuntimeException closing) {
                writeState();
            }
        }

        /** The saved file could not be read. Keep it, so nothing is lost. */
        @JavascriptInterface
        public void broken() {
            state.getBaseFile().renameTo(new File(getFilesDir(), "state-" + System.currentTimeMillis() + ".json"));
        }

        @JavascriptInterface
        public String photo(String key) {
            try {
                return Base64.encodeToString(new AtomicFile(photoFile(key)).readFully(), Base64.NO_WRAP);
            } catch (IOException e) {
                return "";
            }
        }

        @JavascriptInterface
        public boolean putPhoto(String key, String base64) {
            AtomicFile f = new AtomicFile(photoFile(key));
            FileOutputStream o = null;
            try {
                o = f.startWrite();
                o.write(Base64.decode(base64, Base64.DEFAULT));
                f.finishWrite(o);
                return true;
            } catch (IOException | IllegalArgumentException e) {
                if (o != null) f.failWrite(o);
                return false;
            }
        }

        /** The image open in Colours. It stays on this phone and is never backed up. Empty text removes it. */
        @JavascriptInterface
        public void keepImage(String base64) {
            AtomicFile f = image();
            if (base64.isEmpty()) {
                f.delete();
                return;
            }
            FileOutputStream o = null;
            try {
                o = f.startWrite();
                o.write(Base64.decode(base64, Base64.DEFAULT));
                f.finishWrite(o);
            } catch (IOException | IllegalArgumentException e) {
                if (o != null) f.failWrite(o);
            }
        }

        @JavascriptInterface
        public String loadImage() {
            try {
                return Base64.encodeToString(image().readFully(), Base64.NO_WRAP);
            } catch (IOException e) {
                return "";
            }
        }

        private AtomicFile image() {
            return new AtomicFile(new File(getNoBackupFilesDir(), "image"));
        }

        /** Removes photo files that no note uses any more. */
        @JavascriptInterface
        public void tidy(String keep) {
            Set<String> names = new HashSet<>();
            try {
                JSONArray a = new JSONArray(keep);
                for (int i = 0; i < a.length(); i++) names.add(photoFile(a.getString(i)).getName());
            } catch (JSONException e) {
                return;
            }
            File[] all = photos.listFiles();
            if (all != null) for (File f : all) if (!names.contains(f.getName())) f.delete();
        }

        /** True when the page should confirm it. Newer phones show their own message. */
        @JavascriptInterface
        public boolean copy(String text) {
            runOnUiThread(() -> ((ClipboardManager) getSystemService(CLIPBOARD_SERVICE))
                    .setPrimaryClip(ClipData.newPlainText("Interior Design", text)));
            return Build.VERSION.SDK_INT < 33;
        }

        @JavascriptInterface
        public boolean saveFile(String name, String type, String base64) {
            ContentValues v = new ContentValues();
            v.put(MediaStore.MediaColumns.DISPLAY_NAME, name);
            v.put(MediaStore.MediaColumns.MIME_TYPE, type);
            v.put(MediaStore.MediaColumns.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS);
            v.put(MediaStore.MediaColumns.IS_PENDING, 1);
            Uri u = null;
            try {
                u = getContentResolver().insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, v);
                if (u == null) return false;
                try (OutputStream o = getContentResolver().openOutputStream(u)) {
                    o.write(Base64.decode(base64, Base64.DEFAULT));
                }
                v.clear();
                v.put(MediaStore.MediaColumns.IS_PENDING, 0);
                getContentResolver().update(u, v, null, null);
                return true;
            } catch (Exception e) {
                if (u != null) getContentResolver().delete(u, null, null);
                return false;
            }
        }

        @JavascriptInterface
        public void tap() {
            runOnUiThread(() -> root.performHapticFeedback(HapticFeedbackConstants.LONG_PRESS));
        }

        @JavascriptInterface
        public void colors(String back, String card) {
            local.edit().putString("back", back).putString("card", card).apply();
            runOnUiThread(() -> paint(back, card));
        }

        @JavascriptInterface
        public String version() {
            try {
                android.content.pm.PackageInfo p = getPackageManager().getPackageInfo(getPackageName(), 0);
                return "Version " + p.versionName + " (Build " + p.getLongVersionCode() + ")";
            } catch (Exception e) {
                return "";
            }
        }
    }
}
