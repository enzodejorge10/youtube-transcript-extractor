package com.enzodejorge.transcripta;

import android.app.Activity;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.text.InputType;
import android.view.Gravity;
import android.view.View;
import android.view.WindowInsets;
import android.view.inputmethod.InputMethodManager;
import android.content.Context;
import android.widget.AdapterView;
import android.widget.ArrayAdapter;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.Spinner;
import android.widget.TextView;
import android.widget.Toast;

import com.chaquo.python.PyObject;
import com.chaquo.python.Python;
import com.chaquo.python.android.AndroidPlatform;

import org.json.JSONArray;
import org.json.JSONObject;

import java.util.ArrayList;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public class MainActivity extends Activity {
    private static final int CREATE_FILE = 4102;
    private static final int BG = Color.rgb(11, 16, 32);
    private static final int PANEL = Color.rgb(17, 26, 43);
    private static final int FIELD = Color.rgb(11, 20, 36);
    private static final int TEXT = Color.rgb(242, 245, 251);
    private static final int MUTED = Color.rgb(151, 167, 190);
    private static final int BLUE = Color.rgb(76, 139, 255);

    private final ExecutorService executor = Executors.newSingleThreadExecutor();
    private final ArrayList<String> languageCodes = new ArrayList<>();
    private EditText urlInput;
    private EditText transcriptOutput;
    private TextView status;
    private TextView wordCount;
    private Spinner languageSpinner;
    private Button fetchButton;
    private Button copyButton;
    private Button saveButton;
    private boolean loading = false;
    private boolean settingLanguages = false;
    private String currentLanguage = "";

    @Override
    public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setStatusBarColor(BG);
        getWindow().setNavigationBarColor(BG);
        getWindow().getDecorView().setSystemUiVisibility(0);
        if (!Python.isStarted()) Python.start(new AndroidPlatform(this));
        buildUi();
    }

    private void buildUi() {
        ScrollView scroll = new ScrollView(this);
        scroll.setFillViewport(true);
        scroll.setBackgroundColor(BG);
        LinearLayout outer = new LinearLayout(this);
        outer.setOrientation(LinearLayout.VERTICAL);
        outer.setPadding(dp(20), dp(24), dp(20), dp(20));
        scroll.addView(outer);
        scroll.setOnApplyWindowInsetsListener((view, insets) -> {
            int left, top, right, bottom;
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
                android.graphics.Insets bars = insets.getInsets(WindowInsets.Type.systemBars());
                left = bars.left;
                top = bars.top;
                right = bars.right;
                bottom = bars.bottom;
            } else {
                left = insets.getSystemWindowInsetLeft();
                top = insets.getSystemWindowInsetTop();
                right = insets.getSystemWindowInsetRight();
                bottom = insets.getSystemWindowInsetBottom();
            }
            outer.setPadding(dp(20) + left, dp(24) + top, dp(20) + right, dp(20) + bottom);
            return insets;
        });

        TextView heading = label("Obtener transcripción", 23, TEXT, true);
        outer.addView(heading, params(LinearLayout.LayoutParams.MATCH_PARENT, -2));
        TextView intro = label("Pega un enlace de YouTube para extraer sus subtítulos.", 13, MUTED, false);
        LinearLayout.LayoutParams introParams = params(-1, -2);
        introParams.topMargin = dp(7);
        introParams.bottomMargin = dp(20);
        outer.addView(intro, introParams);

        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setPadding(dp(18), dp(19), dp(18), dp(18));
        card.setBackground(round(PANEL, 18, 0x332D405D));
        outer.addView(card, params(-1, -1));

        card.addView(label("ENLACE DEL VÍDEO", 10, MUTED, true), params(-1, -2));
        urlInput = new EditText(this);
        urlInput.setSingleLine(true);
        urlInput.setTextSize(14);
        urlInput.setTextColor(TEXT);
        urlInput.setHintTextColor(Color.rgb(103, 119, 144));
        urlInput.setHint("https://www.youtube.com/watch?v=...");
        urlInput.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_URI);
        urlInput.setPadding(dp(13), 0, dp(13), 0);
        urlInput.setBackground(round(FIELD, 10, 0x55384C69));
        LinearLayout.LayoutParams inputParams = params(-1, dp(50));
        inputParams.topMargin = dp(9);
        card.addView(urlInput, inputParams);

        fetchButton = button("Obtener transcripción", true);
        LinearLayout.LayoutParams fetchParams = params(-1, dp(48));
        fetchParams.topMargin = dp(11);
        card.addView(fetchButton, fetchParams);
        fetchButton.setOnClickListener(v -> extract(""));
        urlInput.setOnEditorActionListener((view, action, event) -> {
            extract("");
            return true;
        });

        status = label("", 12, MUTED, false);
        status.setMinHeight(dp(38));
        status.setGravity(Gravity.CENTER_VERTICAL);
        card.addView(status, params(-1, -2));

        LinearLayout resultHeading = new LinearLayout(this);
        resultHeading.setGravity(Gravity.CENTER_VERTICAL);
        resultHeading.setOrientation(LinearLayout.HORIZONTAL);
        TextView resultTitle = label("Transcripción", 16, TEXT, true);
        resultHeading.addView(resultTitle, new LinearLayout.LayoutParams(0, -2, 1));
        wordCount = label("", 11, MUTED, false);
        resultHeading.addView(wordCount, params(-2, -2));
        LinearLayout.LayoutParams headingParams = params(-1, -2);
        headingParams.topMargin = dp(5);
        headingParams.bottomMargin = dp(9);
        card.addView(resultHeading, headingParams);

        languageSpinner = new Spinner(this);
        languageSpinner.setVisibility(View.GONE);
        languageSpinner.setBackground(round(FIELD, 9, 0x55384C69));
        card.addView(languageSpinner, params(-1, dp(43)));
        languageSpinner.setOnItemSelectedListener(new AdapterView.OnItemSelectedListener() {
            @Override public void onItemSelected(AdapterView<?> parent, View view, int position, long id) {
                if (!settingLanguages && position >= 0 && position < languageCodes.size()) {
                    String code = languageCodes.get(position);
                    if (!code.equals(currentLanguage) && !transcriptOutput.getText().toString().isEmpty()) extract(code);
                }
            }
            @Override public void onNothingSelected(AdapterView<?> parent) { }
        });

        transcriptOutput = new EditText(this);
        transcriptOutput.setGravity(Gravity.TOP | Gravity.START);
        transcriptOutput.setTextSize(14);
        transcriptOutput.setTextColor(Color.rgb(220, 229, 242));
        transcriptOutput.setHintTextColor(Color.rgb(107, 124, 148));
        transcriptOutput.setHint("La transcripción aparecerá aquí…");
        transcriptOutput.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_MULTI_LINE | InputType.TYPE_TEXT_FLAG_CAP_SENTENCES);
        transcriptOutput.setSingleLine(false);
        transcriptOutput.setPadding(dp(13), dp(12), dp(13), dp(12));
        transcriptOutput.setBackground(round(FIELD, 10, 0x55384C69));
        transcriptOutput.setMinLines(9);
        transcriptOutput.setMaxLines(15);
        transcriptOutput.setEnabled(false);
        LinearLayout.LayoutParams outputParams = params(-1, dp(270));
        outputParams.topMargin = dp(10);
        card.addView(transcriptOutput, outputParams);

        LinearLayout actions = new LinearLayout(this);
        actions.setOrientation(LinearLayout.HORIZONTAL);
        actions.setGravity(Gravity.CENTER_VERTICAL);
        LinearLayout.LayoutParams actionsParams = params(-1, dp(48));
        actionsParams.topMargin = dp(13);
        card.addView(actions, actionsParams);
        TextView credit = label("Enzo de Jorge", 11, MUTED, false);
        actions.addView(credit, new LinearLayout.LayoutParams(0, -2, 1));
        copyButton = button("Copiar", false);
        saveButton = button("Guardar TXT", true);
        copyButton.setEnabled(false);
        saveButton.setEnabled(false);
        actions.addView(copyButton, params(-2, dp(43)));
        LinearLayout.LayoutParams saveParams = params(-2, dp(43));
        saveParams.leftMargin = dp(8);
        actions.addView(saveButton, saveParams);
        copyButton.setOnClickListener(v -> copyTranscript());
        saveButton.setOnClickListener(v -> saveTranscript());

        TextView note = label("Necesita conexión a Internet y subtítulos disponibles en YouTube.", 11, Color.rgb(117, 132, 154), false);
        LinearLayout.LayoutParams noteParams = params(-1, -2);
        noteParams.topMargin = dp(14);
        outer.addView(note, noteParams);
        setContentView(scroll);
    }

    private void extract(String requestedLanguage) {
        if (loading) return;
        String videoId = videoId(urlInput.getText().toString());
        if (videoId == null) {
            showError("Introduce un enlace válido de YouTube.");
            return;
        }
        loading = true;
        transcriptOutput.setText("");
        wordCount.setText("");
        copyButton.setEnabled(false);
        saveButton.setEnabled(false);
        languageCodes.clear();
        settingLanguages = true;
        languageSpinner.setAdapter(null);
        languageSpinner.setVisibility(View.GONE);
        settingLanguages = false;
        fetchButton.setEnabled(false);
        fetchButton.setText("Obteniendo…");
        status.setTextColor(Color.rgb(142, 182, 255));
        status.setText("Conectando con YouTube y buscando subtítulos…");
        ((InputMethodManager) getSystemService(Context.INPUT_METHOD_SERVICE))
                .hideSoftInputFromWindow(urlInput.getWindowToken(), 0);

        executor.execute(() -> {
            try {
                PyObject module = Python.getInstance().getModule("transcripts");
                String json = module.callAttr("extract", videoId, requestedLanguage).toString();
                JSONObject result = new JSONObject(json);
                runOnUiThread(() -> applyResult(result));
            } catch (Exception exception) {
                runOnUiThread(() -> showError("No se pudo obtener la transcripción. Comprueba tu conexión e inténtalo de nuevo."));
            }
        });
    }

    private void applyResult(JSONObject result) {
        loading = false;
        fetchButton.setEnabled(true);
        fetchButton.setText("Obtener transcripción");
        String error = result.optString("error", "");
        if (!error.isEmpty()) {
            showError(error);
            return;
        }
        String transcript = result.optString("text", "");
        currentLanguage = result.optString("selected", "");
        transcriptOutput.setText(transcript);
        int words = transcript.trim().isEmpty() ? 0 : transcript.trim().split("\\s+").length;
        wordCount.setText(String.format(java.util.Locale.getDefault(), "%d %s", words, words == 1 ? "palabra" : "palabras"));

        JSONArray languages = result.optJSONArray("languages");
        languageCodes.clear();
        ArrayList<String> labels = new ArrayList<>();
        int selectedPosition = 0;
        String selected = result.optString("selected", "");
        if (languages != null) {
            for (int i = 0; i < languages.length(); i++) {
                JSONObject language = languages.optJSONObject(i);
                if (language == null) continue;
                String code = language.optString("code", "");
                String name = language.optString("name", code);
                languageCodes.add(code);
                labels.add(name + (language.optBoolean("generated") ? " · automática" : ""));
                if (code.equals(selected)) selectedPosition = languageCodes.size() - 1;
            }
        }
        if (!labels.isEmpty()) {
            settingLanguages = true;
            ArrayAdapter<String> adapter = new ArrayAdapter<>(this, android.R.layout.simple_spinner_item, labels);
            adapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);
            languageSpinner.setAdapter(adapter);
            languageSpinner.setSelection(selectedPosition, false);
            languageSpinner.setVisibility(View.VISIBLE);
            languageSpinner.post(() -> settingLanguages = false);
        }
        status.setTextColor(Color.rgb(112, 215, 164));
        status.setText("Transcripción lista · " + labels.size() + (labels.size() == 1 ? " idioma disponible" : " idiomas disponibles"));
        copyButton.setEnabled(true);
        saveButton.setEnabled(true);
    }

    private void showError(String message) {
        loading = false;
        fetchButton.setEnabled(true);
        fetchButton.setText("Obtener transcripción");
        status.setTextColor(Color.rgb(255, 151, 158));
        status.setText(message);
    }

    private void copyTranscript() {
        String value = transcriptOutput.getText().toString();
        ClipboardManager clipboard = (ClipboardManager) getSystemService(CLIPBOARD_SERVICE);
        clipboard.setPrimaryClip(ClipData.newPlainText("Transcripción", value));
        Toast.makeText(this, "Transcripción copiada", Toast.LENGTH_SHORT).show();
    }

    private void saveTranscript() {
        Intent intent = new Intent(Intent.ACTION_CREATE_DOCUMENT);
        intent.addCategory(Intent.CATEGORY_OPENABLE);
        intent.setType("text/plain");
        intent.putExtra(Intent.EXTRA_TITLE, "transcripcion.txt");
        startActivityForResult(intent, CREATE_FILE);
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode == CREATE_FILE && resultCode == RESULT_OK && data != null && data.getData() != null) {
            Uri uri = data.getData();
            try (java.io.OutputStream stream = getContentResolver().openOutputStream(uri)) {
                if (stream == null) throw new java.io.IOException("No se pudo abrir el archivo.");
                stream.write(transcriptOutput.getText().toString().getBytes(java.nio.charset.StandardCharsets.UTF_8));
                Toast.makeText(this, "Archivo TXT guardado", Toast.LENGTH_SHORT).show();
            } catch (Exception exception) {
                Toast.makeText(this, "No se pudo guardar el archivo", Toast.LENGTH_LONG).show();
            }
        }
    }

    private String videoId(String input) {
        try {
            Uri uri = Uri.parse(input.trim());
            String host = uri.getHost();
            if (host == null) return null;
            String scheme = uri.getScheme();
            if (scheme == null || !(scheme.equalsIgnoreCase("https") || scheme.equalsIgnoreCase("http")) || uri.getUserInfo() != null) return null;
            host = host.toLowerCase(java.util.Locale.ROOT);
            String candidate = null;
            if (host.equals("youtu.be") || host.equals("www.youtu.be")) {
                String path = uri.getPath();
                if (path != null) candidate = path.replaceFirst("^/", "").split("/")[0];
            } else if (host.equals("youtube-nocookie.com") || host.equals("www.youtube-nocookie.com")) {
                Matcher matcher = Pattern.compile("^/embed/([A-Za-z0-9_-]{11})/?$").matcher(uri.getPath() == null ? "" : uri.getPath());
                if (matcher.matches()) candidate = matcher.group(1);
            } else if (host.equals("youtube.com") || host.equals("www.youtube.com") || host.equals("m.youtube.com")) {
                candidate = uri.getQueryParameter("v");
                if (candidate == null) {
                    Matcher matcher = Pattern.compile("^/(?:shorts|embed|live)/([A-Za-z0-9_-]{11})/?$").matcher(uri.getPath() == null ? "" : uri.getPath());
                    if (matcher.find()) candidate = matcher.group(1);
                }
            }
            return candidate != null && candidate.matches("[A-Za-z0-9_-]{11}") ? candidate : null;
        } catch (Exception exception) {
            return null;
        }
    }

    private TextView label(String value, int size, int color, boolean bold) {
        TextView view = new TextView(this);
        view.setText(value);
        view.setTextSize(size);
        view.setTextColor(color);
        if (bold) view.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        return view;
    }

    private Button button(String text, boolean accent) {
        Button button = new Button(this);
        button.setText(text);
        button.setTextSize(13);
        button.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        button.setAllCaps(false);
        button.setTextColor(TEXT);
        button.setPadding(dp(13), 0, dp(13), 0);
        button.setBackground(round(accent ? BLUE : Color.rgb(29, 45, 68), 11, 0x00000000));
        button.setAlpha(1f);
        return button;
    }

    private GradientDrawable round(int fill, int radius, int stroke) {
        GradientDrawable drawable = new GradientDrawable();
        drawable.setColor(fill);
        drawable.setCornerRadius(dp(radius));
        if (stroke != 0) drawable.setStroke(dp(1), stroke);
        return drawable;
    }

    private LinearLayout.LayoutParams params(int width, int height) {
        return new LinearLayout.LayoutParams(width, height);
    }

    private int dp(int value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }

    @Override
    protected void onDestroy() {
        executor.shutdownNow();
        super.onDestroy();
    }
}
