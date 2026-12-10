// Author::ImaadUllahKhanYameen
// Home-screen widget: up to five short lines the app has saved. Text only: no network, no ads, no private data.
// Figures for "today" are replaced by the `stale` lines once that day is over, even if the app was not opened.
package PACKAGE;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.graphics.Color;
import android.os.Build;
import android.view.View;
import android.widget.RemoteViews;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

public class InfoWidget extends AppWidgetProvider {
    private static final String STORE = "widget";
    private static final int[] LINES = {R.id.line1, R.id.line2, R.id.line3, R.id.line4, R.id.line5};

    /** data: {"day":"2026-12-10","lines":[..],"stale":[..],"bg":"#rrggbb","ink":"#rrggbb","accent":"#rrggbb"} */
    static boolean save(Context context, String data) {
        if (data == null || data.length() > 4000) return false;
        context.getSharedPreferences(STORE, Context.MODE_PRIVATE).edit().putString("data", data).apply();
        AppWidgetManager.getInstance(context).updateAppWidget(new ComponentName(context, InfoWidget.class), draw(context));
        return true;
    }

    /** Asks the launcher to add the widget. False when it cannot. */
    static boolean pin(Context context) {
        if (Build.VERSION.SDK_INT < 26) return false;
        AppWidgetManager manager = AppWidgetManager.getInstance(context);
        return manager.isRequestPinAppWidgetSupported() && manager.requestPinAppWidget(new ComponentName(context, InfoWidget.class), null, null);
    }

    @Override
    public void onUpdate(Context context, AppWidgetManager manager, int[] ids) {
        for (int id : ids) manager.updateAppWidget(id, draw(context));
    }

    private static RemoteViews draw(Context context) {
        RemoteViews views = new RemoteViews(context.getPackageName(), R.layout.widget_info);
        views.setTextViewText(R.id.widget_title, context.getString(R.string.app_name));
        int flags = PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= 23 ? PendingIntent.FLAG_IMMUTABLE : 0);
        views.setOnClickPendingIntent(R.id.widget_root, PendingIntent.getActivity(context, 0, new Intent(context, MainActivity.class), flags));
        int shown = 0;
        try {
            JSONObject data = new JSONObject(context.getSharedPreferences(STORE, Context.MODE_PRIVATE).getString("data", "{}"));
            int ink = colour(data.optString("ink"), Color.WHITE);
            views.setInt(R.id.widget_root, "setBackgroundColor", colour(data.optString("bg"), Color.rgb(19, 28, 46)));
            views.setTextColor(R.id.widget_title, colour(data.optString("accent"), Color.rgb(96, 165, 250)));
            views.setTextColor(R.id.widget_empty, ink);
            String day = data.optString("day");
            boolean over = !day.isEmpty() && !day.equals(new SimpleDateFormat("yyyy-MM-dd", Locale.US).format(new Date()));
            JSONArray lines = data.optJSONArray(over ? "stale" : "lines");
            for (; lines != null && shown < lines.length() && shown < LINES.length; shown++) {
                views.setTextViewText(LINES[shown], lines.getString(shown));
                views.setTextColor(LINES[shown], ink);
            }
        } catch (JSONException ignored) {
            // damaged or missing data: show the empty message
        }
        for (int i = 0; i < LINES.length; i++) views.setViewVisibility(LINES[i], i < shown ? View.VISIBLE : View.GONE);
        views.setViewVisibility(R.id.widget_empty, shown == 0 ? View.VISIBLE : View.GONE);
        return views;
    }

    private static int colour(String value, int fallback) {
        if (value.matches("#[0-9a-fA-F]{3}")) value = value.replaceAll("([0-9a-fA-F])", "$1$1"); // #fff
        return value.matches("#[0-9a-fA-F]{6}") ? Color.parseColor(value) : fallback;
    }
}
