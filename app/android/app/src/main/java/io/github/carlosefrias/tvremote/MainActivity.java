package io.github.carlosefrias.tvremote;

import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import androidx.activity.EdgeToEdge;
import com.getcapacitor.BridgeActivity;

/**
 * The page (web/app.js) receives every way of opening the app as one
 * tvremote:// link, through the App plugin's "appUrlOpen" event:
 *   tvremote://setup?k=SECRET[&s=SERVER]  from the "Abrir na app" button of the web page
 *   tvremote://share?text=LINK            from Partilhar -> TV in the YouTube app
 * Android delivers a share as ACTION_SEND, which the App plugin ignores, so it is
 * turned into the equivalent tvremote://share link here.
 */
public class MainActivity extends BridgeActivity {

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        // When Android recreates the app (from the recent apps list, or after it
        // was closed in the background), it hands back the intent that first
        // opened it: don't send the same video or key again.
        boolean replayed = savedInstanceState != null ||
            (getIntent().getFlags() & Intent.FLAG_ACTIVITY_LAUNCHED_FROM_HISTORY) != 0;
        setIntent(replayed ? new Intent(Intent.ACTION_MAIN) : toLink(getIntent()));
        super.onCreate(savedInstanceState);
        EdgeToEdge.enable(this);
    }

    @Override
    protected void onNewIntent(Intent intent) {
        intent = toLink(intent);
        setIntent(intent);
        super.onNewIntent(intent);
    }

    private static Intent toLink(Intent intent) {
        if (intent == null || !Intent.ACTION_SEND.equals(intent.getAction())) return intent;
        CharSequence text = intent.getCharSequenceExtra(Intent.EXTRA_TEXT);
        if (text == null) text = intent.getStringExtra(Intent.EXTRA_SUBJECT);
        Uri link = Uri.parse("tvremote://share?text=" + Uri.encode(text == null ? "" : text.toString()));
        return new Intent(Intent.ACTION_VIEW, link);
    }
}
