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
    private EditText endpoint, apiKey, adminToken, prompt, appName, packageName, appDescription, coderComponents, memoryInput;
    private TextView transcript, status;
    private String lastProjectId = "";
    private final JSONArray chatHistory = new JSONArray();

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
        apiKey.setHint("SANOR API anahtarı");
        root.addView(apiKey);

        adminToken = new EditText(this);
        adminToken.setSingleLine(true);
        adminToken.setHint("Yönetici tokeni (yalnızca ADMIN)");
        root.addView(adminToken);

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
        moduleRowOne.addView(moduleButton("BRAIN", "/v1/brain/status"));
        moduleRowOne.addView(moduleButton("CODER", "/v1/coder/capabilities"));
        moduleRowOne.addView(moduleButton("APP BUILDER", "/v1/app-builder/capabilities"));
        root.addView(moduleRowOne);

        LinearLayout moduleRowTwo = new LinearLayout(this);
        moduleRowTwo.addView(moduleButton("MEMORY", "/v1/memory"));
        moduleRowTwo.addView(moduleButton("CONTROL", "/v1/control/integrations"));
        moduleRowTwo.addView(moduleButton("STUDIO", "/v1/studio/projects"));
        moduleRowTwo.addView(moduleButton("ADMIN", "/v1/admin/status"));
        root.addView(moduleRowTwo);

        TextView builderTitle = sectionTitle("APP BUILDER · UYGULAMA OLUŞTUR");
        root.addView(builderTitle);
        appName = field("Uygulama adı");
        packageName = field("Paket adı · com.sanor.ornek");
        appDescription = field("Uygulama açıklaması: not, sayaç veya görev listesi");
        root.addView(appName);
        root.addView(packageName);
        root.addView(appDescription);
        root.addView(buttonAction("Android projesi oluştur", v -> createAppProject()));
        root.addView(buttonAction("Son projeyi derle", v -> buildLastProject()));

        TextView coderTitle = sectionTitle("SANOR CODER · BİLEŞENLERDEN KOD");
        root.addView(coderTitle);
        coderComponents = field("JSON bileşenleri");
        coderComponents.setMinLines(3);
        coderComponents.setGravity(android.view.Gravity.TOP);
        coderComponents.setText("[{\"type\":\"text\",\"label\":\"Merhaba\"},{\"type\":\"button\",\"label\":\"Kaydet\"}]");
        root.addView(coderComponents);
        root.addView(buttonAction("Java kodu üret", v -> generateCode()));
        root.addView(buttonAction("Bileşenlerden Android projesi oluştur", v -> createFromComponents()));

        TextView memoryTitle = sectionTitle("SANOR MEMORY · HAFIZA");
        root.addView(memoryTitle);
        memoryInput = field("Kaydedilecek not");
        root.addView(memoryInput);
        LinearLayout memoryActions = new LinearLayout(this);
        memoryActions.addView(buttonAction("Notu kaydet", v -> saveMemory()));
        memoryActions.addView(buttonAction("Hafızayı göster", v -> loadMemory()));
        root.addView(memoryActions);

        LinearLayout tools = new LinearLayout(this);
        tools.addView(buttonAction("Dosya seç", v -> pickFile()));
        tools.addView(buttonAction("Paylaş", v -> shareText()));
        tools.addView(buttonAction("Kamera", v -> openCamera()));
        root.addView(tools);

        ScrollView page = new ScrollView(this);
        page.addView(root);
        setContentView(page);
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
        final String key = label.equals("ADMIN") ? adminToken.getText().toString().trim() : apiKey.getText().toString().trim();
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

    private TextView sectionTitle(String value) {
        TextView t = new TextView(this);
        t.setText(value);
        t.setTextColor(0xffa99cff);
        t.setTextSize(16);
        t.setPadding(0, 18, 0, 6);
        return t;
    }

    private EditText field(String hint) {
        EditText e = new EditText(this);
        e.setSingleLine(false);
        e.setTextSize(14);
        e.setHint(hint);
        return e;
    }

    private JSONObject jsonObject(String value) throws Exception {
        return new JSONObject(value);
    }

    private void generateCode() {
        final String apiBase = base();
        final String key = apiKey.getText().toString().trim();
        try {
            JSONObject body = new JSONObject();
            body.put("app_name", appName.getText().toString().trim().isEmpty() ? "SANOR Uygulamam" : appName.getText().toString().trim());
            body.put("package_name", packageName.getText().toString().trim().isEmpty() ? "com.sanor.generated" : packageName.getText().toString().trim());
            body.put("components", new JSONArray(coderComponents.getText().toString()));
            status.setText("CODER çalışıyor...");
            worker.execute(() -> {
                try {
                    JSONObject result = request("POST", "/v1/coder/generate", body, apiBase, key);
                    String source = result.optString("source", "Kod üretilemedi.");
                    runOnUiThread(() -> {
                        append("SANOR CODER · " + result.optInt("component_count") + " bileşen\n" + source);
                        status.setText("Java kodu üretildi");
                    });
                } catch (Exception e) {
                    runOnUiThread(() -> status.setText("CODER: " + e.getMessage()));
                }
            });
        } catch (Exception e) {
            status.setText("Bileşen JSON hatası: " + e.getMessage());
        }
    }

    private void createFromComponents() {
        final String apiBase = base();
        final String key = apiKey.getText().toString().trim();
        try {
            JSONObject body = new JSONObject();
            body.put("name", appName.getText().toString().trim());
            body.put("package_name", packageName.getText().toString().trim());
            body.put("components", new JSONArray(coderComponents.getText().toString()));
            status.setText("Android projesi oluşturuluyor...");
            worker.execute(() -> {
                try {
                    JSONObject result = request("POST", "/v1/app-builder/from-spec", body, apiBase, key);
                    lastProjectId = result.optString("project_id", "");
                    runOnUiThread(() -> {
                        append("Proje oluşturuldu: " + lastProjectId + " · " + result.optString("generation_mode"));
                        status.setText("Proje hazır. APK için derleme düğmesine bas.");
                    });
                } catch (Exception e) {
                    runOnUiThread(() -> status.setText("Proje oluşturma: " + e.getMessage()));
                }
            });
        } catch (Exception e) {
            status.setText("Bileşen JSON hatası: " + e.getMessage());
        }
    }

    private void createAppProject() {
        final String apiBase = base();
        final String key = apiKey.getText().toString().trim();
        try {
            JSONObject body = new JSONObject();
            body.put("name", appName.getText().toString().trim());
            body.put("package_name", packageName.getText().toString().trim());
            body.put("prompt", appDescription.getText().toString().trim());
            status.setText("SANOR proje hazırlıyor...");
            worker.execute(() -> {
                try {
                    JSONObject result = request("POST", "/v1/app-builder/generate", body, apiBase, key);
                    lastProjectId = result.optString("project_id", "");
                    runOnUiThread(() -> {
                        append("APP BUILDER · " + lastProjectId + " · " + result.optString("generation_mode"));
                        status.setText("Android proje dosyaları oluşturuldu");
                    });
                } catch (Exception e) {
                    runOnUiThread(() -> status.setText("APP BUILDER: " + e.getMessage()));
                }
            });
        } catch (Exception e) {
            status.setText("Proje bilgisi hatalı: " + e.getMessage());
        }
    }

    private void buildLastProject() {
        if (lastProjectId.isEmpty()) {
            status.setText("Önce bu oturumda bir proje oluştur.");
            return;
        }
        final String apiBase = base();
        final String key = apiKey.getText().toString().trim();
        status.setText("APK derleniyor...");
        worker.execute(() -> {
            try {
                JSONObject result = request("POST", "/v1/app-builder/projects/" + lastProjectId + "/build", new JSONObject(), apiBase, key);
                runOnUiThread(() -> {
                    append("APK hazır: " + result.optString("apk_path") + " · " + result.optString("size_bytes") + " bayt");
                    status.setText("APK başarıyla oluşturuldu");
                });
            } catch (Exception e) {
                runOnUiThread(() -> status.setText("APK derleme: " + e.getMessage()));
            }
        });
    }

    private void saveMemory() {
        String note = memoryInput.getText().toString().trim();
        if (note.isEmpty()) {
            status.setText("Önce hafızaya kaydedilecek notu yaz.");
            return;
        }
        final String apiBase = base();
        final String key = apiKey.getText().toString().trim();
        JSONObject body = new JSONObject();
        try { body.put("content", note); } catch (Exception ignored) { return; }
        worker.execute(() -> {
            try {
                JSONObject result = request("POST", "/v1/memory", body, apiBase, key);
                runOnUiThread(() -> {
                    append("Hafızaya kaydedildi · #" + result.optString("id"));
                    memoryInput.setText("");
                    status.setText("Not kaydedildi");
                });
            } catch (Exception e) {
                runOnUiThread(() -> status.setText("Hafıza: " + e.getMessage()));
            }
        });
    }

    private void loadMemory() {
        final String apiBase = base();
        final String key = apiKey.getText().toString().trim();
        worker.execute(() -> {
            try {
                JSONObject result = request("GET", "/v1/memory", null, apiBase, key);
                runOnUiThread(() -> {
                    append("SANOR MEMORY · " + result.optJSONArray("items"));
                    status.setText("Hafıza yüklendi");
                });
            } catch (Exception e) {
                runOnUiThread(() -> status.setText("Hafıza: " + e.getMessage()));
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
                chatHistory.put(item);
                while (chatHistory.length() > 12) chatHistory.remove(0);
                JSONObject body = new JSONObject();
                body.put("model", "sanor");
                body.put("messages", chatHistory);
                body.put("max_tokens", 160);
                JSONObject result = request("POST", "/v1/chat/completions", body, apiBase, key);
                String answer = result.getJSONArray("choices").getJSONObject(0)
                    .getJSONObject("message").optString("content", "");
                JSONObject assistantItem = new JSONObject();
                assistantItem.put("role", "assistant");
                assistantItem.put("content", answer);
                chatHistory.put(assistantItem);
                while (chatHistory.length() > 12) chatHistory.remove(0);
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
