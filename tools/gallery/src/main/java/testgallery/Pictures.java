package testgallery;

import android.content.ContentProvider;
import android.content.ContentValues;
import android.database.Cursor;
import android.graphics.Bitmap;
import android.net.Uri;
import android.os.ParcelFileDescriptor;

import java.io.File;
import java.io.FileNotFoundException;
import java.io.FileOutputStream;
import java.io.IOException;

/** Plain pictures in one colour each. */
public class Pictures extends ContentProvider {
    private static final int[] COLOURS = {0xFFC46A4F, 0xFF8A9A7B, 0xFF223355};

    @Override
    public ParcelFileDescriptor openFile(Uri u, String mode) throws FileNotFoundException {
        int n = Integer.parseInt(u.getLastPathSegment());
        File f = new File(getContext().getCacheDir(), n + ".png");
        Bitmap b = Bitmap.createBitmap(300, 400, Bitmap.Config.ARGB_8888);
        b.eraseColor(COLOURS[n - 1]);
        try (FileOutputStream o = new FileOutputStream(f)) {
            b.compress(Bitmap.CompressFormat.PNG, 100, o);
        } catch (IOException e) {
            throw new FileNotFoundException(e.getMessage());
        }
        return ParcelFileDescriptor.open(f, ParcelFileDescriptor.MODE_READ_ONLY);
    }

    @Override public boolean onCreate() { return true; }
    @Override public String getType(Uri u) { return "image/png"; }
    @Override public Cursor query(Uri u, String[] c, String w, String[] a, String o) { return null; }
    @Override public Uri insert(Uri u, ContentValues v) { return null; }
    @Override public int delete(Uri u, String w, String[] a) { return 0; }
    @Override public int update(Uri u, ContentValues v, String w, String[] a) { return 0; }
}
