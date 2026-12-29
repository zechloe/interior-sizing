package app.interiorsizing;

import android.content.ContentProvider;
import android.content.ContentValues;
import android.content.Context;
import android.database.Cursor;
import android.database.MatrixCursor;
import android.net.Uri;
import android.os.ParcelFileDescriptor;
import android.provider.OpenableColumns;

import java.io.File;
import java.io.FileNotFoundException;

/** Lets the page read the copies of picked photos. Only this app can use it. */
public class PickProvider extends ContentProvider {
    static File folder(Context c) {
        File f = new File(c.getCacheDir(), "picks");
        f.mkdirs();
        return f;
    }

    static Uri uri(File f) {
        return Uri.parse("content://app.interiorsizing.picks/" + f.getName());
    }

    private File file(Uri u) {
        return new File(folder(getContext()), new File(String.valueOf(u.getLastPathSegment())).getName());
    }

    @Override
    public boolean onCreate() {
        return true;
    }

    @Override
    public ParcelFileDescriptor openFile(Uri u, String mode) throws FileNotFoundException {
        return ParcelFileDescriptor.open(file(u), ParcelFileDescriptor.MODE_READ_ONLY);
    }

    @Override
    public Cursor query(Uri u, String[] columns, String where, String[] args, String order) {
        String[] want = columns != null ? columns : new String[]{OpenableColumns.DISPLAY_NAME, OpenableColumns.SIZE};
        MatrixCursor c = new MatrixCursor(want);
        MatrixCursor.RowBuilder row = c.newRow();
        for (String w : want) row.add(OpenableColumns.DISPLAY_NAME.equals(w) ? file(u).getName() : OpenableColumns.SIZE.equals(w) ? file(u).length() : null);
        return c;
    }

    @Override
    public String getType(Uri u) {
        return "image/*";
    }

    @Override
    public Uri insert(Uri u, ContentValues v) {
        return null;
    }

    @Override
    public int delete(Uri u, String where, String[] args) {
        return 0;
    }

    @Override
    public int update(Uri u, ContentValues v, String where, String[] args) {
        return 0;
    }
}
