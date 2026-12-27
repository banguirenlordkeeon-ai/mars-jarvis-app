import os, subprocess
def edit(path, old, new):
    s = open(path).read()
    assert old in s, 'Missing: ' + old
    open(path, 'w').write(s.replace(old, new, 1))
S = 'app/src/main/java/com/mars/jarvis/JarvisService.java'
M = 'app/src/main/java/com/mars/jarvis/MainActivity.java'
edit('app/build.gradle', 'dependencies {', "dependencies {\n    implementation 'com.google.android.gms:play-services-auth:21.3.0'")
edit(S, 'if (said.isEmpty()) return;', 'if (said.isEmpty()) return;\n            note("Heard: " + said);')
edit(S, 'jarvis|jervis|travis', 'jarvis|jervis|travis|service|jar vis')
edit(S, 'ears.startListening(this);', 'ears.startListening(this);\n                note("Jarvis: Microphone ready.");')
edit(S, 'if (voice.speak(reply', 'main.postDelayed(this::resume, 6000);\n        if (voice.speak(reply')
edit(S, 'Matcher m = Pattern.compile("timer for', 'if (mail(low)) return;\n            Matcher m = Pattern.compile("timer for')
s = open(S).read()
line = [l for l in s.splitlines() if 'String reply = ask(' in l][0]
edit(S, line, r'''                String reply = ask("You are Jarvis, a factual and logical assistant. Never invent facts, emails, payments, appointments or actions. If you do not know or cannot do something, say so plainly. No role-play. Under 80 words. Recent chat, which may contain errors:\n" + recent, key);''')
edit(S, '    private String ask(', r'''    static com.google.android.gms.auth.api.identity.AuthorizationRequest gmail() {
        return com.google.android.gms.auth.api.identity.AuthorizationRequest.builder().setRequestedScopes(Collections.singletonList(
            new com.google.android.gms.common.api.Scope("https://www.googleapis.com/auth/gmail.readonly"))).build();
    }

    private final List<JSONObject> mails = new ArrayList<>();

    private boolean mail(String low) {
        if (!low.matches(".*(e ?mail|gmail|inbox).*")) return false;
        Matcher n = Pattern.compile("(open|read) e ?mail (number )?(\\d)").matcher(low);
        if (n.find()) {
            int i = Integer.parseInt(n.group(3)) - 1;
            if (i < 0 || i >= mails.size()) say("Ask me to brief your emails first.");
            else if (n.group(1).equals("open")) view(mails.get(i));
            else say(android.text.Html.fromHtml(mails.get(i).optString("snippet"), 0).toString());
            return true;
        }
        Matcher f = Pattern.compile("e ?mails? from (.+)").matcher(low);
        Matcher w = Pattern.compile("(find|search).*e ?mails? (for|about) (.+)").matcher(low);
        String query = f.find() ? "from:(" + f.group(1) + ")" : w.find() ? w.group(3) : null;
        if (query == null && low.matches(".*(open|redirect|go to|take me).*")) {
            if (low.contains("the e") && !mails.isEmpty()) view(mails.get(0));
            else {
                Intent app = getPackageManager().getLaunchIntentForPackage("com.google.android.gm");
                if (app == null) say("Gmail is not installed.");
                else { go(app); say("Opening Gmail."); }
            }
            return true;
        }
        if (query == null && !low.matches(".*(brief|check|read|summar|new|latest|show).*")) return false;
        String q = query == null ? "in:inbox" : query;
        com.google.android.gms.auth.api.identity.Identity.getAuthorizationClient(this).authorize(gmail())
            .addOnSuccessListener(r -> {
                if (r.hasResolution() || r.getAccessToken() == null) say("Open the app and tap Connect Gmail.");
                else new Thread(() -> fetch(q, r.getAccessToken())).start();
            })
            .addOnFailureListener(e -> say("Gmail sign in failed."));
        return true;
    }

    private void view(JSONObject m) {
        go(new Intent(Intent.ACTION_VIEW, Uri.parse("https://mail.google.com/mail/u/0/#all/" + m.optString("threadId"))));
        say("Opening that email.");
    }

    private JSONObject get(String path, String token) throws Exception {
        HttpURLConnection c = (HttpURLConnection) new URL("https://gmail.googleapis.com/gmail/v1/users/me/" + path).openConnection();
        c.setRequestProperty("Authorization", "Bearer " + token);
        c.setConnectTimeout(15000);
        c.setReadTimeout(30000);
        if (c.getResponseCode() != 200) throw new IOException("Gmail error " + c.getResponseCode());
        StringBuilder all = new StringBuilder();
        try (BufferedReader in = new BufferedReader(new InputStreamReader(c.getInputStream(), "UTF-8"))) {
            String line;
            while ((line = in.readLine()) != null) all.append(line);
        }
        return new JSONObject(all.toString());
    }

    private void fetch(String q, String token) {
        try {
            JSONArray list = get("messages?maxResults=5&q=" + URLEncoder.encode(q, "UTF-8"), token).optJSONArray("messages");
            List<JSONObject> found = new ArrayList<>();
            StringBuilder out = new StringBuilder();
            for (int i = 0; list != null && i < list.length(); i++) {
                JSONObject m = get("messages/" + list.getJSONObject(i).getString("id") + "?format=metadata&metadataHeaders=From&metadataHeaders=Subject", token);
                found.add(m);
                String from = "unknown", subject = "no subject";
                JSONArray h = m.getJSONObject("payload").getJSONArray("headers");
                for (int k = 0; k < h.length(); k++) {
                    String name = h.getJSONObject(k).getString("name"), value = h.getJSONObject(k).getString("value");
                    if (name.equalsIgnoreCase("From")) from = value.replaceAll("<.*>", "").trim();
                    if (name.equalsIgnoreCase("Subject")) subject = value;
                }
                out.append("\n").append(i + 1).append(". ").append(from).append(": ").append(subject).append(".");
            }
            main.post(() -> {
                if (dead) return;
                mails.clear();
                mails.addAll(found);
                say(found.isEmpty() ? "I found no matching emails." : "Here are the emails:" + out);
            });
        } catch (Exception e) {
            main.post(() -> { if (!dead) say("I could not read Gmail. " + e.getMessage()); });
        }
    }

    private String ask(''')
edit(M, 'button("AI key", () -> {', r'''button("Connect Gmail", () ->
            com.google.android.gms.auth.api.identity.Identity.getAuthorizationClient(this).authorize(JarvisService.gmail())
                .addOnSuccessListener(r -> {
                    if (!r.hasResolution()) { toast("Gmail connected"); return; }
                    try { startIntentSenderForResult(r.getPendingIntent().getIntentSender(), 9, null, 0, 0, 0); }
                    catch (Exception e) { toast(e.getMessage()); }
                })
                .addOnFailureListener(e -> toast(e.getMessage())));
        button("AI key", () -> {''')
edit(M, 'private void run(String command) {', r'''private void toast(String t) { Toast.makeText(this, t, Toast.LENGTH_LONG).show(); }

    @Override
    protected void onActivityResult(int request, int result, Intent data) {
        super.onActivityResult(request, result, data);
        if (request != 9) return;
        try {
            com.google.android.gms.auth.api.identity.Identity.getAuthorizationClient(this).getAuthorizationResultFromIntent(data);
            toast("Gmail connected");
        } catch (Exception e) { toast("Not connected: " + e.getMessage()); }
    }

    private void run(String command) {''')
out = subprocess.check_output('keytool -list -v -keystore jarvis.keystore -storepass "$SIGNING_PASSWORD"', shell=True, text=True)
print('::notice::' + [l.strip() for l in out.splitlines() if 'SHA1:' in l][0])
