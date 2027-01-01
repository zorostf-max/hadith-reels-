# hadith-reels

Animated reels of Sahih al-Bukhari hadiths, in order, each with points from Shaykh Ibn Uthaymeen's explanation. Published to Instagram, YouTube (Short) and TikTok for the Instagram account @hadithdaily.bukhari (renamed from 963aperture_soul on 2026-11-13; Metricool still lists the brand as "963aperture_soul"), **only after the owner approves each video on Telegram**.

- `tool/template.html` + `tool/render.py`: the animation. `python3 tool/render.py data/bukhari-NNN.json videos/bukhari-NNN.mp4` renders a video; add `--check` (and an output path in a scratch folder) to write one still per scene instead. `--theme morning|noon|night` overrides the data file's theme.
- `data/bukhari-NNN.json`: content of each video. `videos/bukhari-NNN.mp4` + `.txt`: the video and its post caption.
- **Background follows the publishing time** (owner's request): `morning` = 08:00 slot (dawn sky, sun rising behind the dome), `noon` (blue midday sky, sun high — not used while there are only 2 daily slots), `night` = 20:00 slot (night sky, crescent moon, lit lanterns). The mapping is in `state.json` → `slot_themes`.
- **Telegram goes through the GitHub Actions bridge** (`telegram/README.md`) since 2026-11-09 — never use AnythingMCP's Telegram tools (the owner's AnythingMCP trial ends 2026-11-12) and never call getUpdates yourself. Anywhere this runbook says "tell the owner on Telegram", queue a `sendMessage` job to the owner's chat_id and push.
- **Language (owner's request 2026-12-15):** every message to the owner — Telegram, push notifications, run summaries — is in Arabic, never English (only his reply words ok / no stay English).
- `state.json`: shared state between scheduled runs. Always pull before reading it, and commit + push after changing it.
- Public video URL used for Telegram and publishing: `https://raw.githubusercontent.com/zorostf-max/hadith-reels-/main/videos/bukhari-NNN.mp4`


## Links block (owner's request 2026-11-13, after YouTube enabled advanced features: links in descriptions are now clickable; Facebook + Threads added 2026-11-18)

Every caption/description of every series (hadith, seerah episodes and compilations, stories) puts this block **right before the hashtags** (TikTok-only captions excepted — they stay short):

```
━━━━━━━━━━
📲 تابعنا:
▶️ يوتيوب: https://www.youtube.com/@hadithdailybukhari
📸 إنستغرام: https://www.instagram.com/hadithdaily.bukhari
🎵 تيك توك: https://www.tiktok.com/@hadithdaily.bukhari
📘 فيسبوك: https://www.facebook.com/hadithdaily.bukhari
🧵 ثريدز: https://www.threads.com/@hadithdaily.bukhari
✈️ تيليغرام: https://t.me/HadithDailyAr
🔔 <series line>
```
`<series line>`: hadith «اشترك ليصلك حديث جديد كل اثنين وأربعاء وجمعة» · seerah «اشترك ليصلك كل جديد: حلقة سيرة كل ثلاثاء وخميس» · stories «اشترك ليصلك كل جديد: قصة كل سبت». The channel is connected to vidIQ (channelId `UCJJ_4UdsjkE92RvBUEbnjrA`), so `vidiq_update_video` can fix a published video's title/description if needed.

## Follow plan (owner's decision 2026-11-19: viewers watch but do not follow) — applies to EVERY video of every series (hadith, seerah, stories)

1. **Spoken reason to follow, at the end of the narration** (after the engagement question, ≤ 12 words, one line, same narrator voice):
   - hadith (`narration_text.outro` = the closing question + this line): «تابِعنا ليصلَك حديثٌ جديد كلَّ اثنينٍ وأربعاءٍ وجمعة». Keep the reel ≤ 55 s (shorten the point, not the hadith).
   - seerah: the father's closing line becomes «هذه حكايةُ يومِ <الخميس/الثلاثاء> إن شاءَ الله، فتابِعونا حتى لا تفوتَكم».
   - stories Part 1: «وماذا حدثَ بعدَ ذلك؟ تابِعنا حتى لا يفوتَك الجزءُ الثاني الساعةَ السادسةَ مساءً». Part 2 / the long video: «تابِعنا لتصلَك قصةٌ جديدة كلَّ سبت».
2. **Follow button at the end of the video:** built into the renderers — `tool/template.html` (hadith outro: pulsing «تابِعنا +» button + @hadithdaily.bukhari) and `seerah/render_episode.py` (last FOLLOW_SECS = 2.2 s of every episode/story; set `"follow_card": false` in a script to drop it, e.g. every compilation part except the last). Check it on the `--check` still.
3. **Follow promise in the caption, line 2** (right after the hook line, so the hook stays the first thing people see; the engagement question moves to line 3): hadith «📌 تابِعنا: حديث كل اثنين وأربعاء وجمعة، وقصة كل سبت» · seerah «📌 تابِعنا: حلقة سيرة كل ثلاثاء وخميس» · stories «📌 تابِعنا: قصة جديدة كل سبت». Same line 2 in the TikTok caption. (Threads/Telegram versions: keep it if it fits.)

---

**Publishing days (owner's decision 2026-11-10): hadith videos are published on Monday, Wednesday and Friday only** (`state.json → publish_days`), **1 video per day at 08:00** Istanbul (owner's decision 2026-12-29, live chat: «اجعل لي جميع الأحاديث 8 صباحا» — before that 20:00 from 2026-12-22, live chat, after the vidIQ audit: the 2nd video of a day got almost nothing — Dec 14: #33 524 views vs #34 2; Dec 16: #35 517 vs #36 0; Dec 18: #37 156 vs #38 10 — so the 12 h experiment, `state.json → experiment_12h_gap`, ended; before that: 2 videos at 08:00 + 20:00, and earlier 10:00 / 18:00). Tuesday and Thursday belong to the seerah series; nothing is published at the weekend. "The next publishing day" below always means the next Monday, Wednesday or Friday after today (Mon → Wed, Wed → Fri, Fri → Mon) — never "today + 2 days".

## RUNBOOK A — prepare a batch (runs on each publishing day — Mon/Wed/Fri — at ~17:20, so the previews reach the owner the evening before; the batch is for the next publishing day)

1. `git pull`. Read `state.json`. If `pending_batch` exists with status `awaiting` and its `publish_date` is later than today, stop (a batch is already waiting for approval). **Also stop if a hadith is already scheduled for the next publishing day's 08:00 slot** (a video carried over from the previous batch, see RUNBOOK B step 4) — that day is full; the next batch is prepared on the following publishing day. If it is still `awaiting` (or partly unanswered) and its `publish_date` is today or earlier, the owner did not reply before the single morning check: its unapproved, unrejected hadiths were NOT published, so put them first in the new batch (their data/videos already exist; re-render only if the theme for the new slot differs) and do not count them as published.
2. Pick **1** hadith number (owner's decision 2026-12-22: 1 video per publishing day; at 08:00 since 2026-12-29) — if a hadith is carried over from step 1, it is the batch and you pick no new one: first any numbers listed in `rejected_notes` (redo them and apply the owner's note), then continue from `next_hadith`.
3. For each hadith, research with WebSearch/WebFetch:
   - The exact text of Sahih al-Bukhari hadith N (e.g. dorar.net, sunnah.com, shamela.ws). Use the narrator chain only from the Companion onward (عن ... رضي الله عنه/عنها).
   - Ibn Uthaymeen's explanation of this hadith: his شرح صحيح البخاري, or his other works on the same hadith (شرح الأربعين النووية، شرح رياض الصالحين، فتاوى). Use only points you actually found in a source, paraphrased faithfully, never invented. If no explanation by Ibn Uthaymeen can be found for this hadith, the owner's rule is: use the verified explanation of another trusted Saudi scholar of Ahl al-Sunnah wal-Jama'ah — for example الشيخ عبد العزيز بن باز، الشيخ صالح الفوزان، الشيخ عبد المحسن العباد، الشيخ عبد الكريم الخضير، الشيخ صالح آل الشيخ، أو فتاوى اللجنة الدائمة — taken from their own books, official websites (e.g. binbaz.org.sa, alfawzan.af.org.sa, shkhudheir.com) or recorded lessons. Name that scholar accurately in the "الشرح" scene (`scholar` field), in the caption heading («من شرح الشيخ … حفظه الله / رحمه الله» as fits) and in the sources, and mention the substitution in the Telegram preview message. Never use scholars outside that description, and never attribute a point to a scholar without a source. If none of them has a findable explanation, skip the hadith and say why in the Telegram message.
4. Write `data/bukhari-NNN.json` (schema below). Matn: full text with tashkeel when available; if the hadith is very long, keep the Prophet's ﷺ words (the core statement) and say «مختصر» in the caption. Set `"theme"` from the slot the video is planned for: `morning` (08:00, the only slot since 2026-12-29). Split the matn into pages of at most ~24 words. Keep each isnad/point line short (≤ ~22 characters per line, use `<br>`).
   **Short format (owner's decision 2026-11-07, after the first analytics: only 22% of Instagram viewers passed 3 s and the average watch was 5 s of a 64 s video):**
   - **Exactly 1 point** in `points` — the single most striking, practical benefit from the explanation (the rest may go in the caption).
   - **Target 30–45 s, hard maximum 55 s.** Prefer 1 matn page; if the hadith is long, keep only the Prophet's words (صلى الله عليه وسلم) on one or two pages and write «مختصر» in the caption.
   - Use 1 isnad line (the Companion only).
   - Speed up the fixed scenes with `"durations": {"intro": 2.5, "isnad": 3, "sharh": 2.2, "outro": 6.5}`. The hook stays first (3.4 s) and is drawn fully visible from frame 0 (no fade-in) with its narration starting at 0.05 s, so the question is on screen and spoken from the very first second.
   - After rendering, read the duration that render.py prints; if it is over 55 s, shorten the matn or the point and render again (owner's decision 2026-11-13: keep the length up to 55 s; only the opening and the cover changed).
   - render.py also writes `videos/bukhari-NNN.cover.jpg` (the hook on the full background): commit it with the video and look at it before sending the preview — the question must be fully visible and readable.
   **Hook and closing question (owner's rule, every video):** set `"hook"` — a short, gripping question drawn faithfully from the hadith itself, shown as the very first scene to stop the scroll (e.g. «ماذا رأى النبي<br><span class="gold">صلى الله عليه وسلم</span><br>بين السماء والأرض<br>فرجع يقول: زمّلوني؟»; ≤ ~4 short lines, no claim beyond the hadith text) — and `"question"` — an engagement question shown on the outro (e.g. «ما أكثر ما لفت نظرك<br>في هذا الحديث؟ اكتبه في التعليقات»; vary it per video).
   **Hook = a moment from the hadith (owner's decision 2026-12-13, msg 685 «تم نفذ الاقتراح» approving the weekly report's suggestion):** open every reel with a concrete scene, statement or striking moment taken from the hadith itself in the first 3 s (e.g. «لماذا لم يخرج النبي ﷺ مع كل سريّة وهو يحبّ ذلك؟», «ليلةٌ واحدة… يُغفر لمن قامها ما تقدّم من ذنبه!») — not a general introductory question. Goal: Instagram skip rate under 50%.
4b. **Narration (owner's decision 2026-11-08: every new video is read aloud by the ElevenLabs voice "Hijazi Voice", voice_id `fkqevZRU7Xj52dY1CTkq`, model `eleven_v4`. Still no music, ever.)**
   - Add `narration_text` to the data file: one plain-text line per scene id that should be spoken — `hook` (the hook question), `isnad` (e.g. «عن عمرَ بنِ الخطّاب رضي الله عنه قال:»), `matn0` (and `matn1` if there is a second page; the exact matn of that page with full tashkeel), `pt0` (the point, as one or two spoken sentences, faithful to the source), `outro` (the closing question + the follow line from «Follow plan»). No HTML. Write «صلّى الله عليه وسلّم» in full and put tashkeel on the hadith text and on names so they are pronounced correctly.
   - For each line call ElevenLabs `creative_generate_speech` with `voice_id` `fkqevZRU7Xj52dY1CTkq`, `model_id` `eleven_v4`, **`generations_count: 1`** (one take — saves credits), all clips of one hadith on one flow (`creative_create_flow` first, named «bukhari-NNN»). Poll `creative_get_flow_run_status` until done; never call generate twice to retry.
   - Download each clip: `curl -sSfL -o data/audio/bukhari-NNN/<scene>.mp3 "<content_url>"`, then set `"narration": {"hook": "audio/bukhari-NNN/hook.mp3", ...}` in the data file (paths relative to `data/`). `render.py` places each clip 0.35 s into its scene and stretches the scene to fit, so keep the short-format `durations` as the minimums.
   - **If ElevenLabs refuses to generate** (e.g. "Free Tier access has been disabled", "busy", no credits): do not retry in a loop; keep any clips that did finish, render the video silent (or with only the clips you have only if hook + matn + point are all present), and tell the owner on Telegram «⚠️ لم يُضف التعليق الصوتي: ElevenLabs رفض التوليد (<السبب>)».
   - **If the download is refused** (HTTP 403 from the sandbox proxy — the host `elevenlabsusercontent.com` must be allowed in the account's network settings), do not retry: render the video silent as before, and say in the Telegram preview message «⚠️ لم يُضف التعليق الصوتي: تحميل الصوت محجوب في إعدادات الشبكة».
   - **Names:** follow «Pronunciation of names» below (bracket direction, trim the spoken tail, check the vowel).
   - The narrated video must still be ≤ 55 s: if it is longer, shorten the point or keep only the Prophet's words of the matn, regenerate only the changed clip, and render again.
5. Run `--check`, look at the stills (text must fit inside the arch, nothing cut off, the background matches its theme), fix the data if needed, then render the mp4. Keep files under 19 MB.
6. Write `videos/bukhari-NNN.txt` caption (one text goes to all three platforms, and TikTok/Reels show only the first lines, so those lines must carry the post): **first line = the hook question + « 🤔»** (same wording as `hook`, without HTML), **second line = the follow promise («Follow plan» above), third line = «💬 » + the closing question**, blank line, title line, hadith text, «من شرح الشيخ ابن عثيمين رحمه الله:» numbered points (the video shows one; the caption may list up to 3), then «📚 المصادر:» with exact sources (book, chapter, hadith number; the sharh book you used), then one call-to-action line (owner's request 2026-11-11), varied from video to video, e.g. «❤️ إن نفعك الحديث فاضغط إعجاب وشاركه، واكتب جوابك في التعليقات 👇» or «🤍 شارك الأجر: أعجب بالمنشور وانشره، وأخبرنا في التعليقات 👇», then the links block (see «Links block» below), then 3–5 hashtags (topic first, e.g. #صحيح_البخاري #حديث_نبوي + 1–3 topic tags). **Instagram allows at most 5 hashtags per post (enforced since Dec 2025; more = reduced reach), so use 3–5 relevant hashtags, never more.** Max 2,000 characters.
7. Commit + push the json, mp4 and txt.
8. Telegram — through the GitHub bridge (see `telegram/README.md`; chat_id from state): queue a `sendVideo` job for each video by its raw URL with a short caption «الحديث رقم N — <موضوع قصير> — يُنشر <الوقت>», then a `sendMessage` job with the text below; commit + push once, then `python3 telegram/tg.py wait <jobs>` and store the returned message_ids in `pending_batch.preview_message_ids` (if `wait` fails, say so in the run summary). The message:
   «📋 دفعة <التاريخ>: فيديو جاهز للمراجعة (يُنشر الساعة ٨ صباحًا).
   ✅ للموافقة أرسل: ok
   ❌ للرفض مع ملاحظة: no <ملاحظتك>
   ⏰ تُفحص موافقتك مرة واحدة الساعة ٧:٢٥ صباح يوم النشر (<التاريخ>)، فأرسل ردّك قبلها.
   لن يُنشر شيء قبل موافقتك.»
9. Set `pending_batch` = `{"publish_date": "<the next publishing day = the next Monday, Wednesday or Friday after today, YYYY-MM-DD>", "hadiths": [n1], "status": "awaiting", "approved": [], "rejected": [], "scheduled": {}}`, advance `next_hadith` past the new numbers (not past redone ones), clear `rejected_notes` entries you redid. Commit + push.

## RUNBOOK B — check approval and schedule (runs ONCE on each publishing day — Mon/Wed/Fri — at ~07:25 (before the 08:00 slot) — owner's request: a single approval check)

1. `git pull`. Read `state.json`. If there is no `pending_batch`, or its status is `done`, stop quietly.
2. First refresh the inbox (GitHub's timer is unreliable): queue `python3 telegram/tg.py queue getMe '{}' --ref inbox-refresh`, commit + push, `tg.py wait` it. Then read the owner's replies with `python3 telegram/tg.py inbox` (the GitHub bridge saves them to `telegram/inbox.jsonl` every 15 minutes; it already keeps only the owner's chat). Keep messages sent after the batch previews (`message_id` greater than the first of `preview_message_ids`, or `date_utc` after the previews). Save their raw text into `pending_batch.messages` so later runs still see them.
3. Interpret the owner's replies. The owner's chosen reply words are English: `ok` / `yes` / `approve` alone = all approved; `ok 1` = that position; `no 2 <note>` / `reject 2 <note>` = rejected with a note (the note may be in Arabic). Also accept the Arabic equivalents (موافق، رفض) and Arabic or Western digits, case-insensitive. Numbers refer to positions in the batch (since 2026-12-22 a batch has 1 video, so `no <note>` without a number = reject it; older 2-video batches still use positions 1–2). If the meaning is unclear, ask on Telegram (a `sendMessage` job through the bridge) and stop.
4. For each approved, not-yet-scheduled video, in order, take the next free slot (the `slots` in state.json: only 08:00 Europe/Istanbul since 2026-12-29 (20:00 from 2026-12-22) — **one hadith video per day**) starting on `publish_date`; if that slot is taken (e.g. an old 2-video batch was approved), use 08:00 of the next publishing day (Mon/Wed/Fri) — never a Tuesday, Thursday or weekend, and never two hadith videos on one day. A video moved to a later day stays in `pending_batch` (status stays `awaiting` until every video is scheduled or rejected; RUNBOOK A step 1 then sees that day is full). The approval check runs at ~07:25, so 08:00 is reachable; if a run is late past ~07:50, ask the owner on Telegram whether to publish at 08:00 the next publishing day or later today. Telegram channel jobs for the 08:00 slot use `--not-before 04:55:00Z`; the bridge sends them at the first tick after that (the 08:05 tick, or any push). Schedule it with Metricool `createScheduledPost`, blogId from state, ONE post with providers instagram + youtube (TikTok gets its own post, see below):
   - media: the raw GitHub URL; text: the caption file content
   - videoThumbnailUrl (owner's request 2026-11-13): the cover rendered next to the video, `https://raw.githubusercontent.com/zorostf-max/hadith-reels-/<commit-sha>/videos/bukhari-NNN.cover.jpg` (commit-pinned). It is the hook question on the full background, so the reel's tile in the profile grid and the feed preview are not an empty sky. If the cover file is missing (videos rendered before 2026-11-13), re-render to get it; never send the field without a real file.
   - instagramData `{"type":"REEL"}`
   - youtubeData `{"title": "<curiosity hook> | الحديث N من صحيح البخاري"` (owner's request 2026-11-13, after comparing with the top Arabic Islamic channels: the title must make people want to know — a question or a striking moment from the hadith, then the number. Examples now on the channel: «ماذا حدث للنبي ﷺ في غار حراء فرجع يرجف فؤاده؟ | الحديث 3 من صحيح البخاري», «رسالة من النبي ﷺ إلى إمبراطور الروم: «أسلم تسلم»… فماذا فعل هرقل؟ | الحديث 7 من صحيح البخاري». Only what the hadith itself says — no exaggeration, no claim beyond the text; ≤100 chars), "type":"short", "privacy":"public", "category":"EDUCATION", "madeForKids": false, "tags": [...]}`
   - tiktokData `{"title": "<same title, shorter>", "privacyOption":"PUBLIC_TO_EVERYONE", "autoAddMusic": false, "disableComment": false, "disableDuet": false, "disableStitch": false}`
   **TikTok gets its own post and its own caption (owner's request 2026-11-13, TikTok plan):** do NOT put tiktok in the same Metricool post. Schedule a SECOND `createScheduledPost` at the same time with providers **tiktok only**, the same media (and `videoThumbnailUrl` if used above), and as `text` the TikTok caption below; the first post keeps the other providers. TikTok caption (≤ 600 characters — TikTok search reads the first line and the hashtags, people do not read long text):
   - line 1: the hook question or striking moment + one emoji, with the words people search for (e.g. «حديث نبوي», «قصة من صحيح البخاري», «السيرة النبوية», the topic word);
   - line 2: «💬 » + the engagement question;
   - line 3: the series line («📖 الحديث N من صحيح البخاري بالترتيب» / «🎬 السيرة النبوية للأطفال · الحلقة N» / «🕌 قصص من صحيح البخاري · القصة N») + «تابعنا للحلقة القادمة 🤍»;
   - line 4: «📚 » + the short source (book + number), no long text;
   - line 5: 4–5 hashtags only, relevant ones (e.g. #حديث_نبوي #صحيح_البخاري #قصص_اسلامية #السيرة_النبوية #اسلام), never a long tag list.
   Save it next to the main caption as `<name>.tiktok.txt` and commit it. tiktokData stays as below (no added music).
   **Facebook + Threads (owner's request 2026-11-18):** add provider facebook with facebookData `{"type":"REEL"}` to the Instagram + YouTube post (if Facebook alone makes it fail, schedule again once without it), and schedule a SEPARATE Threads post at the same slot (same video, threadsData `{}`, short Arabic text ≤ 500 chars: hook question, hadith text if it fits, engagement question, then ONE topic hashtag on its own last line: #حديث_نبوي — Threads makes the first hashtag the post's topic, so no other hashtags; save it as `<name>.threads.txt`); if Threads fails, skip it. Mention any skip in the owner's summary.
   **Engagement (owner's decision 2026-11-18, comments were almost zero):** on the Instagram + YouTube + Facebook post set `firstCommentText` = the engagement question + « 👇» (e.g. «💬 على من ستُلقي السلام اليوم؟ اكتب جوابك هنا 👇»; if rejected, schedule once without it and say so; never on Threads), and schedule a SEPARATE Facebook Story at the same slot (providers facebook, facebookData `{"type":"STORY"}`, same video, no text; if it fails, skip it and say so).
   **Before scheduling, match the background to the slot:** the slot's theme is `slot_themes[<HH:MM>]` in state.json. If the video's data file has a different `theme` (e.g. the owner approved late, or only some videos, so a video moved to another slot), set `theme` in `data/bukhari-NNN.json`, re-render `videos/bukhari-NNN.mp4`, commit + push, and use the commit-pinned URL `https://raw.githubusercontent.com/zorostf-max/hadith-reels-/<commit-sha>/videos/bukhari-NNN.mp4` as the media (the `main` URL is cached for minutes and could serve the old file). If re-rendering would push past the slot's 10-minute margin, take the next slot of the same theme instead. Mention any background change in the Telegram summary.
   **YouTube playlist (owner's request 2026-11-13):** Metricool cannot add a video to a playlist, so in the owner's Telegram summary add one line: «📂 أضف الحديث N إلى قائمة التشغيل "صحيح البخاري بالترتيب | حديث وشرح" في يوتيوب» (or the owner asks Claude to do it from his browser).
   **Telegram channel too (owner's request 2026-11-09):** right after scheduling a video on Metricool, queue it for the public channel `state.json → telegram_channel` (@HadithDailyAr) at the same slot: `python3 telegram/post_hadith.py N --at <5 minutes before the slot, in UTC, e.g. 08:00 Istanbul → 04:55:00Z, 20:00 → 16:55:00Z> [--video-url <commit-pinned URL if re-rendered>]`, then commit + push. Same video and caption as TikTok; the script splits a caption longer than 1024 characters into the video caption + one text message. The bridge holds the jobs and sends them at the 08:05 / 20:05 tick (a separate scheduled task pushes one at those times). Record the job names in `pending_batch.scheduled[N].telegram_jobs`.
   Record the slot, theme and plannerUrl in `pending_batch.scheduled`, and add the number to `published`.
5. Rejected videos: put `{N: "<note>"}` into `rejected_notes` so the next batch redoes them; do not publish them.
6. Send one Telegram message (a `sendMessage` job through the bridge, then `tg.py wait`) summarising what was scheduled (times) and what was rejected. When every video in the batch is scheduled or rejected, set status `done`. Commit + push.
7. Never publish a video the owner did not approve. Never change already scheduled posts unless the owner asks.

## Pronunciation of names (owner's request 2026-11-23, after «عُبادة» was voiced «عِبادة» in hadith 18) — applies to every narrated line of every series (hadith, seerah, stories)

The voice often ignores the tashkeel on the FIRST letter of a name. For every clip that contains a name from the list below (or any other name whose first vowel is a damma or kasra):
1. Write the name with full tashkeel in the `tts` / `narration_text` line, and add an English direction in square brackets at the END of the prompt, e.g. `… رَضِيَ اللهُ عَنْهُ: [pronounce the name as "Ubaadah", starting with the vowel u]`.
2. **The model reads the bracket text aloud** (it does not treat it as a silent direction). So after downloading, cut the clip at the silence right after the Arabic: find it with `ffmpeg -i clip.mp3 -af silencedetect=n=-40dB:d=0.15 -f null -`, then `ffmpeg -y -i clip.mp3 -t <silence_start+0.2> -af "afade=t=out:st=<t-0.13>:d=0.13" -c:a libmp3lame -b:a 128k out.mp3`. Keep the bracketed direction out of `narration_text` / the script file (they hold only what is heard).
3. Check the name: get the word's start/end with ElevenLabs `creative_transcribe_audio` (connect_from = the speech node; costs 0 credits; the transcript simply echoes the prompt, but its `words` timings are usable), then `python3 tool/check_vowel.py <clip> <start> <end>` (needs `pip install praat-parselmouth --break-system-packages`). If it reports the wrong vowel, regenerate that ONE clip once with a stronger direction; if it is still wrong, keep the better take and tell the owner in the preview message which name to listen to.

| Name (tashkeel) | Say | First vowel |
|---|---|---|
| عُبادة بن الصّامت | Ubaadah ibn as-Saamit | u |
| عُمَر بن الخطّاب | Umar | u |
| عُثْمان بن عفّان | Uthmaan | u |
| ابن عُثَيْمِين | Uthaymeen | u |
| أُبَيّ بن كَعْب | Ubayy ibn Ka'b | u |
| أُسامة بن زَيْد | Usaamah | u |
| مُعاذ بن جَبَل | Mu'aadh ibn Jabal | u |
| حُذَيْفة بن اليَمان | Hudhayfah | u |
| أبو هُرَيْرة | Abu Hurayrah | u |
| النُّعْمان بن بَشِير | an-Nu'maan ibn Basheer | u |
| أبو سعيد الخُدْرِيّ | al-Khudri | u |
| عِمْران بن حُصَيْن | Imraan ibn Husayn | i, then u |
| عَمْرو بن العاص / عبد الله بن عَمْرو | Amr (the و is silent) | a |
| أَنَس بن مالك | Anas | a |
| عَلْقَمة | Alqamah | a |
| عَبْد الله بن عَبّاس | Abdullah ibn Abbaas | a |
| سَعْد بن أبي وَقّاص، بنو سَعْد | Sa'd | a |
| حَلِيمة السَّعْدِيّة | Haleemah as-Sa'diyyah | a |
| عَائِشَة | Aa'ishah | a |
| جُرَيْج (العابد) | Jurayj | u |
| المُنَجِّد (الشيخ محمد صالح) | al-Munajjid | u (after al-) |
| أُمّ أَيْمَن | Umm Ayman | u |
| عبد المُطَّلِب | Abdul-Muttalib | u (after al-) |
| قُرَيْش | Quraysh | u |
| كِنانة، الفِجار | Kinaanah, al-Fijaar | i |
| أبو قُبَيْس (جبل) | Abu Qubays | u |
| الزُّبَيْر بن عبد المطلب | az-Zubayr | u (after al-) |
| عبد الله بن جُدْعان | Jud'aan | u |
| أبو ذَرّ | Abu Dharr | a |
| أبو بَكْرة | Abu Bakrah | a |
| البَرَاء بن عازِب | al-Baraa' ibn 'Aazib | a (after al-) |
| عبد الله بن مَسْعود | Abdullah ibn Mas'ood | a |
| هِرَقْل | Hiraql | i |
| جِبْرِيل | Jibreel | i |
| حِراء (غار) | Hiraa' | i |
| خَدِيجة بنت خُوَيْلِد | Khadeejah bint Khuwaylid | a, then u |
| وَرَقَة بن نَوْفَل | Waraqah ibn Nawfal | a |
| فُلانة (في الحديث ٤٣) | fulaanah | u |
| يُوشَع بن نُون | Yoosha' ibn Noon | u |
| الخَضِر | al-Khadir | a (after al-) |
| ابن المُنَيِّر | Ibn al-Munayyir | u (after al-) |
| ابن جُرَيْج | Ibn Jurayj | u |
| القُرْطُبِيّ | al-Qurtubi | u (after al-) |
| طَلْحَة بن عُبَيْد الله | Talhah ibn Ubaydillah | a, then u |

Add every new name you voice to this table (same commit), so later runs reuse it.

## Data schema (`data/bukhari-NNN.json`)

```json
{
  "number": 2,
  "title": "الحديث الثاني",
  "subtitle": "من صحيح الإمام البخاري",
  "header": "صحيح البخاري · كتاب بدء الوحي · ح (٢)",
  "isnad": ["عن أم المؤمنين<br><span class=\"gold\">عائشة</span> رضي الله عنها", "…"],
  "matn_pages": ["page 1 words …", "page 2 words …"],
  "gold_words": [[0, 0, 6]],
  "points": [{"title": "…", "body": "line<br><span class=\"hl\">highlight</span>"}],
  "outro_big": "short takeaway",
  "outro_mid": "one more line",
  "scholar": "optional, HTML; defaults to الشيخ محمد بن صالح<br>العثيمين",
  "scholar_dua": "optional; defaults to رحمه الله — use حفظه الله for a living scholar",
  "theme": "morning | noon | night — background by publishing time (08:00 since 2026-12-29); default night — set morning",
  "hook": "opening question scene (required by the owner)",
  "question": "engagement question on the outro (required by the owner)",
  "audio": "optional; leave out. The owner rejected the synthetic ambience bed, so do not set \"ambience\"",
  "narration_text": {"hook": "…", "isnad": "…", "matn0": "…", "pt0": "…", "outro": "…"},
  "narration": {"hook": "audio/bukhari-NNN/hook.mp3", "isnad": "…", "matn0": "…", "pt0": "…", "outro": "…"}
}
```
`narration` keys are scene ids from the timeline (`hook`, `intro`, `isnad`, `matn0`…, `sharh`, `pt0`…, `outro`); a missing clip file stops the render with an error.
`gold_words`: `[page, firstWord, endWord)` ranges coloured gold. Write «صلى الله عليه وسلم» in full (the font has no ﷺ glyph). Only the Arabic font DejaVu Sans is available. Owner's rule: no music, ever, and never TikTok's auto-added music. The only sound is the Hijazi narration (step 4b); without it the video is silent (the owner rejected the synthetic ambience in tool/audio).
