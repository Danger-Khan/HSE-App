// Author::ImaadUllahKhanYameen
// Capacitor bridge to the home-screen widget.
package PACKAGE;

import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

@CapacitorPlugin(name = "Widgets")
public class WidgetsPlugin extends Plugin {
    @PluginMethod
    public void update(PluginCall call) {
        if (InfoWidget.save(getContext(), call.getString("data"))) call.resolve();
        else call.reject("Bad data");
    }

    @PluginMethod
    public void pin(PluginCall call) {
        JSObject result = new JSObject();
        result.put("asked", InfoWidget.pin(getContext()));
        call.resolve(result);
    }
}
