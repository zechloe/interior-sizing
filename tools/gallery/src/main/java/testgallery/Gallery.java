package testgallery;

import android.app.Activity;
import android.content.ClipData;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.util.Log;

/** Answers at once: one picture, or three when several are allowed. */
public class Gallery extends Activity {
    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        boolean several = getIntent().getBooleanExtra(Intent.EXTRA_ALLOW_MULTIPLE, false);
        Log.i("TestGallery", getIntent().getAction() + " several=" + several);
        Intent out = new Intent().addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
        Uri first = Uri.parse("content://testgallery.pictures/1");
        if (several) {
            ClipData c = ClipData.newRawUri(null, first);
            for (int i = 2; i < 4; i++) c.addItem(new ClipData.Item(Uri.parse("content://testgallery.pictures/" + i)));
            out.setClipData(c);
        } else {
            out.setData(first);
        }
        setResult(RESULT_OK, out);
        finish();
    }
}
