package ai.sanor.client;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.view.View;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import org.json.JSONArray;
import org.json.JSONObject;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public final class MainActivity extends Activity {
    private final ExecutorService worker = Executors.newSingleThreadExecutor();
    private EditText endpoint, apiKey, prompt;
    private TextView transcript, status;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(20, 24, 20, 16);
        root.setBackgroundColor(0xff0b1020);

        TextView title = new TextView(this);
        title.setText("SANOR AI");
        title.setTextSize(27);
        title.setTextColor(0xffa99cff);
        root.addView(title);

        endpoint = new EditText(this);
        endpoint.setSingleLine(true);
        endpoint.setText("http://127.0.0.1:8000");
        endpoint.setHint("SANOR API adresi");
        root.addView(endpoint);

        apiKey = new EditText(this);
        apiKey.setSingleLine(true);
        apiKey.setHint("İsteğe bağlı SANOR API anahtarı");
        root.addView(apiKey);

        status = new TextView(this);
        status.setText("API bağlantısı bekleniyor");
        status.setTextColor(0xffaab8d2);
        root.addView(status);

        ScrollView scroll = new ScrollView(this);
        transcript = new TextView(this);
        transcript.setTextColor(0xffedf2ff);
        transcript.setText("SANOR'a hoş geldin. Önce API sunucusunu başlat.\n");
        transcript.setTextSize(16);
        transcript.setPadding(4, 14, 4, 14);
        scroll.addView(transcript);
        root.addView(scroll, new LinearLayout.LayoutParams(-1, 0, 1));

        prompt = new EditText(this);
        prompt.setHint("Mesajını yaz...");
        root.addView(prompt);

        Button send = button("Gönder");
        send.setOnClickListener(v -> sendMessage());
        root.addView(send);

        TextView modulesTitle = new TextView(this);
        modulesTitle.setText("SANOR MODÜLLERİ");
        modulesTitle.setTextColor(0xffa99cff);
        modulesTitle.setTextSize(16);
        root.addView(modulesTitle);

        LinearLayout moduleRowOne = new LinearLayout(this);
        moduleRowOne.addView(moduleButton("BRAIN", "/health"));
        moduleRowOne.addView(moduleButton("CODER", "/v1/coder/capabilities"));
        moduleRowOne.addView(moduleButton("APP BUILDER", "/v1/app-builder/capabilities"));
        root.addView(moduleRowOne);

        LinearLayout moduleRowTwo = new LinearLayout(this);
        moduleRowTwo.addView(moduleButton("MEMORY", "/v1/memory"));
        moduleRowTwo.addView(moduleButton("CONTROL", "/v1/control/integrations"));
        moduleRowTwo.addView(moduleButton("STUDIO", "/v1/studio/projects"));
        moduleRowTwo.addView(moduleButton("ADMIN", "/v1/admin/status"));
        root.addView(moduleRowTwo);

        LinearLayout tools = new LinearLayout(this);
        tools.addView(buttonAction("Dosya seç", v -> pickFile()));
        tools.addView(buttonAction("Paylaş", v -> shareText()));
        tools.addView(buttonAction("Kamera", v -> openCamera()));
        root.addView(tools);

        setContentView(root);
        checkHealth();
    }

    private Button button(String label) {
        Button b = new Button(this);
        b.setText(label);
        return b;
    }

    private Button buttonAction(String label, View.OnClickListener listener) {
        Button b = new Button(this);
        b.setText(label);
        b.setOnClickListener(listener);
        return b;
    }

    private Button moduleButton(String label, String path) {
        Button b = new Button(this);
        b.setText(label);
        b.setTextSize(10);
        b.setOnClickListener(v -> loadModule(label, path));
        return b;
    }

    private void loadModule(String label, String path) {
        final String apiBase = base();
        final String key = apiKey.getText().toString().trim();
        status.setText(label + " yükleniyor...");
        worker.execute(() -> {
            try {
                JSONObject result = request("GET", path, null, apiBase, key);
                runOnUiThread(() -> {
                    append("[" + label + "] " + result.toString());
                    status.setText(label + " modülü bağlı");
                });
            } catch (Exception e) {
                runOnUiThread(() -> status.setText(label + ": " + e.getMessage()));
            }
        });
    }

    private String base() {
        String value = endpoint.getText().toString().trim();
        while (value.endsWith("/")) value = value.substring(0, value.length() - 1);
        return value;
    }

    private void append(String text) {
        transcript.append(text + "\n");
    }

    private void checkHealth() {
        final String apiBase = base();
        final String key = apiKey.getText().toString().trim();
        worker.execute(() -> {
            try {
                JSONObject result = request("GET", "/health", null, apiBase, key);
                runOnUiThread(() -> status.setText(
                    result.optBoolean("trained_model_available") ?
                    "SANOR API bağlı · model dosyası bulundu" :
                    "SANOR API bağlı · model henüz eğitilmedi"));
            } catch (Exception e) {
                runOnUiThread(() -> status.setText("API bağlantısı kurulamadı: " + e.getMessage()));
            }
        });
    }

    private void sendMessage() {
        String message = prompt.getText().toString().trim();
        if (message.isEmpty()) return;
        prompt.setText("");
        final String apiBase = base();
        final String key = apiKey.getText().toString().trim();
        append("Sen: " + message);
        status.setText("Yanıt bekleniyor...");
        worker.execute(() -> {
            try {
                JSONObject item = new JSONObject();
                item.put("role", "user");
                item.put("content", message);
                JSONArray messages = new JSONArray().put(item);
                JSONObject body = new JSONObject();
                body.put("model", "sanor");
                body.put("messages", messages);
                body.put("max_tokens", 160);
                JSONObject result = request("POST", "/v1/chat/completions", body, apiBase, key);
                String answer = result.getJSONArray("choices").getJSONObject(0)
                    .getJSONObject("message").optString("content", "");
                runOnUiThread(() -> {
                    append("SANOR: " + answer);
                    status.setText("Yanıt alındı");
                });
            } catch (Exception e) {
                runOnUiThread(() -> status.setText("Hata: " + e.getMessage()));
            }
        });
    }

    private JSONObject request(String method, String path, JSONObject body, String apiBase, String key) throws Exception {
        HttpURLConnection connection = (HttpURLConnection) new URL(apiBase + path).openConnection();
        connection.setRequestMethod(method);
        connection.setConnectTimeout(10000);
        connection.setReadTimeout(30000);
        if (!key.isEmpty()) connection.setRequestProperty("Authorization", "Bearer " + key);
        if (body != null) {
            connection.setDoOutput(true);
            connection.setRequestProperty("Content-Type", "application/json; charset=utf-8");
            try (OutputStream out = connection.getOutputStream()) {
                out.write(body.toString().getBytes(StandardCharsets.UTF_8));
            }
        }
        int code = connection.getResponseCode();
        java.io.InputStream stream = code < 400 ? connection.getInputStream() : connection.getErrorStream();
        StringBuilder response = new StringBuilder();
        try (BufferedReader reader = new BufferedReader(new InputStreamReader(stream, StandardCharsets.UTF_8))) {
            String line;
            while ((line = reader.readLine()) != null) response.append(line);
        }
        connection.disconnect();
        JSONObject result = new JSONObject(response.toString());
        if (code >= 400) throw new Exception(result.optString("detail", "HTTP " + code));
        return result;
    }

    private void pickFile() {
        Intent intent = new Intent(Intent.ACTION_OPEN_DOCUMENT);
        intent.setType("*/*");
        intent.addCategory(Intent.CATEGORY_OPENABLE);
        startActivityForResult(intent, 21);
    }

    private void shareText() {
        Intent intent = new Intent(Intent.ACTION_SEND);
        intent.setType("text/plain");
        intent.putExtra(Intent.EXTRA_TEXT, transcript.getText().toString());
        startActivity(Intent.createChooser(intent, "SANOR sohbetini paylaş"));
    }

    private void openCamera() {
        Intent intent = new Intent("android.media.action.IMAGE_CAPTURE");
        if (intent.resolveActivity(getPackageManager()) != null) {
            startActivityForResult(intent, 22);
        } else {
            status.setText("Kamera uygulaması bulunamadı.");
        }
    }

    @Override protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (resultCode != RESULT_OK || data == null) return;
        Uri uri = data.getData();
        if (requestCode == 21 && uri != null) {
            append("Seçilen dosya: " + uri.getLastPathSegment());
        } else if (requestCode == 22) {
            append("Kamera uygulaması fotoğraf döndürdü.");
        }
    }

    @Override protected void onDestroy() {
        worker.shutdownNow();
        super.onDestroy();
    }
}
