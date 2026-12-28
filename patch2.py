def edit(path, old, new):
    s = open(path).read()
    assert old in s, 'Missing: ' + old
    open(path, 'w').write(s.replace(old, new, 1))
S = 'app/src/main/java/com/mars/jarvis/JarvisService.java'
s = open(S).read()
s = '\n'.join('        low = numbers(low);' if 'String[] words' in l else l for l in s.split('\n') if 'n < words.length' not in l)
open(S, 'w').write(s)
edit(S, 'if (mail(low)) return;', 'if (extra(low) || mail(low)) return;')
edit(S, 'if (screen != null) screen.run();', 'if (screen != null) screen.run();\n        status(line);')
edit(S, 'gmail.readonly"))).build();', 'gmail.readonly"), new com.google.android.gms.common.api.Scope("https://www.googleapis.com/auth/calendar.events"), new com.google.android.gms.common.api.Scope("https://www.googleapis.com/auth/tasks"))).build();')
edit(S, '    private String ask(', r'''    private void status(String line) {
        PendingIntent open = PendingIntent.getActivity(this, 0, new Intent(this, MainActivity.class), PendingIntent.FLAG_IMMUTABLE);
        getSystemService(NotificationManager.class).notify(1, new Notification.Builder(this, "j")
            .setSmallIcon(android.R.drawable.ic_btn_speak_now).setContentTitle("Mars Jarvis").setContentText(line)
            .setStyle(new Notification.BigTextStyle().bigText(line)).setOnlyAlertOnce(true).setContentIntent(open).build());
    }

    static String numbers(String s) {
        String[] u = {"zero","one","two","three","four","five","six","seven","eight","nine","ten","eleven","twelve","thirteen","fourteen","fifteen","sixteen","seventeen","eighteen","nineteen"};
        String[] t = {"twenty","thirty","forty","fifty"};
        for (int i = 0; i < t.length; i++) {
            for (int j = 9; j > 0; j--) s = s.replaceAll("\\b" + t[i] + "[ -]" + u[j] + "\\b", "" + (20 + i * 10 + j));
            s = s.replaceAll("\\b" + t[i] + "\\b", "" + (20 + i * 10));
        }
        for (int i = 19; i >= 0; i--) s = s.replaceAll("\\b" + u[i] + "\\b", "" + i);
        return s;
    }

    private void web(String url) {
        go(new Intent(Intent.ACTION_VIEW, Uri.parse(url)));
        say("Right away.");
    }

    private boolean extra(String low) {
        String t = low.replace(':', ' ').replace(".", "");
        Matcher m = Pattern.compile("(alarm|remind me to (.+?)) (?:for|at) (\\d{1,2})(?: (\\d{1,2}))? ?(a ?m|p ?m)").matcher(t);
        if (m.find()) {
            int h = Integer.parseInt(m.group(3)), min = m.group(4) == null ? 0 : Integer.parseInt(m.group(4));
            if (h < 1 || h > 12 || min > 59) { say("That time is not valid."); return true; }
            h = h % 12 + (m.group(5).startsWith("p") ? 12 : 0);
            if (m.group(2) == null) {
                go(new Intent(AlarmClock.ACTION_SET_ALARM).putExtra(AlarmClock.EXTRA_HOUR, h)
                    .putExtra(AlarmClock.EXTRA_MINUTES, min).putExtra(AlarmClock.EXTRA_SKIP_UI, true));
                say("Alarm requested.");
                return true;
            }
            Calendar when = Calendar.getInstance();
            when.set(Calendar.HOUR_OF_DAY, h);
            when.set(Calendar.MINUTE, min);
            when.set(Calendar.SECOND, 0);
            if (t.contains("tomorrow") || when.getTimeInMillis() <= System.currentTimeMillis()) when.add(Calendar.DATE, 1);
            String title = m.group(2).replace("tomorrow", "").trim();
            google("calendar", title, when);
        } else if (low.matches(".*(my calendar|my schedule).*")) google("events", null, null);
        else if (low.startsWith("add task ")) google("add", low.substring(9), null);
        else if (low.matches(".*my tasks.*")) google("tasks", null, null);
        else if (low.startsWith("navigate to ")) web("google.navigation:q=" + Uri.encode(low.substring(12)));
        else if (low.startsWith("search youtube for ")) web("https://www.youtube.com/results?search_query=" + Uri.encode(low.substring(19)));
        else if (low.startsWith("search for ")) web("https://www.google.com/search?q=" + Uri.encode(low.substring(11)));
        else if (low.matches("(call|dial) [0-9 ]+")) web("tel:" + low.replaceAll("[^0-9]", ""));
        else if (low.contains("show alarms") || low.contains("open clock")) { go(new Intent(AlarmClock.ACTION_SHOW_ALARMS)); say("Opening the clock."); }
        else return false;
        return true;
    }

    private void google(String action, String title, Calendar when) {
        com.google.android.gms.auth.api.identity.Identity.getAuthorizationClient(this).authorize(gmail())
            .addOnSuccessListener(r -> {
                if (r.hasResolution() || r.getAccessToken() == null) { say("Open the app and tap Connect Gmail."); return; }
                new Thread(() -> {
                    String reply;
                    try { reply = run(action, title, when, r.getAccessToken()); }
                    catch (Exception e) { reply = "Google request failed. " + e.getMessage(); }
                    String done = reply;
                    main.post(() -> { if (!dead) say(done); });
                }).start();
            })
            .addOnFailureListener(e -> say("Google sign in failed."));
    }

    private String run(String action, String title, Calendar when, String token) throws Exception {
        String events = "https://www.googleapis.com/calendar/v3/calendars/primary/events";
        String tasks = "https://tasks.googleapis.com/tasks/v1/lists/@default/tasks";
        if (action.equals("calendar")) {
            JSONObject start = new JSONObject().put("dateTime", when.toInstant().toString());
            JSONObject end = new JSONObject().put("dateTime", when.toInstant().plusSeconds(900).toString());
            JSONArray alerts = new JSONArray().put(new JSONObject().put("method", "popup").put("minutes", 0))
                .put(new JSONObject().put("method", "email").put("minutes", 0));
            api(events, token, new JSONObject().put("summary", title).put("start", start).put("end", end)
                .put("reminders", new JSONObject().put("useDefault", false).put("overrides", alerts)));
            return "Reminder set for " + DateFormat.getDateTimeInstance(DateFormat.MEDIUM, DateFormat.SHORT).format(when.getTime());
        }
        if (action.equals("add")) {
            api(tasks, token, new JSONObject().put("title", title));
            return "Task added: " + title;
        }
        boolean cal = action.equals("events");
        JSONArray items = api(cal ? events + "?singleEvents=true&orderBy=startTime&maxResults=5&timeMin=" + java.time.Instant.now()
            : tasks + "?showCompleted=false&maxResults=10", token, null).optJSONArray("items");
        if (items == null || items.length() == 0) return cal ? "No upcoming events." : "No open tasks.";
        StringBuilder out = new StringBuilder(cal ? "Coming up:" : "Your tasks:");
        for (int i = 0; i < items.length(); i++) {
            JSONObject item = items.getJSONObject(i);
            out.append("\n").append(item.optString(cal ? "summary" : "title", "Untitled"));
            if (cal) {
                JSONObject st = item.getJSONObject("start");
                out.append(", ").append(st.optString("dateTime", st.optString("date")).replace("T", " at ").replaceAll(":00[+Z].*", ""));
            }
        }
        return out.toString();
    }

    private JSONObject api(String url, String token, JSONObject body) throws Exception {
        HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
        c.setRequestProperty("Authorization", "Bearer " + token);
        c.setConnectTimeout(15000);
        c.setReadTimeout(30000);
        if (body != null) {
            c.setDoOutput(true);
            c.setRequestProperty("Content-Type", "application/json");
            try (OutputStream out = c.getOutputStream()) { out.write(body.toString().getBytes("UTF-8")); }
        }
        if (c.getResponseCode() / 100 != 2) throw new IOException("Error " + c.getResponseCode());
        StringBuilder all = new StringBuilder();
        try (BufferedReader in = new BufferedReader(new InputStreamReader(c.getInputStream(), "UTF-8"))) {
            String line;
            while ((line = in.readLine()) != null) all.append(line);
        }
        return new JSONObject(all.toString());
    }

    private String ask(''')
edit(S, 'Collections.singletonList(', 'java.util.Arrays.asList(')
