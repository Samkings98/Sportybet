
# sking_tales_studio.py - Sking Tales - FIXED: localStorage persistence + 90sec + MOVIE DIALOGUE
# 1 Tale = 1 to 100+ Chapters, ~90 sec each. Same hero, same story, never resets.
import json, os, threading, random, smtplib
from datetime import datetime
from zoneinfo import ZoneInfo
from flask import Flask, jsonify, render_template_string, request
from email.mime.text import MIMEText

LAGOS = ZoneInfo("Africa/Lagos")
app = Flask(__name__)
CHANNEL_NAME = "Sking Tales"
STATE = {"running": False, "last_run": None, "error": None, "ideas": None}
STATE_LOCK = threading.Lock()
SAVED_FILE = "saved_ideas.json"
SERIES_FILE = "series.json"

def lagos_now():
    return datetime.now(LAGOS)

# ===== HEROES / PLACES / SECRETS (same as before, shortened for space) =====
HEROES = [
    ("a lonely truck driver in Texas", "Jake"), ("a single mother in New York", "Emma"),
    ("a retired soldier in Ohio", "Michael"), ("a young nurse in London", "Sophie"),
    ("an old lighthouse keeper in Maine", "Thomas"), ("a baker in a small French village", "Luc"),
    ("a teenage boy in Chicago", "Alex"), ("a homeless veteran in Los Angeles", "David"),
    ("a school teacher in Italy", "Maria"), ("a firefighter in California", "Ryan"),
    ("a fisherman in Norway", "Erik"), ("a widow in Ireland", "Grace"),
    ("a taxi driver in Berlin", "Hans"), ("a college girl in Boston", "Lily"),
    ("a farmer in Kansas", "John"), ("a detective in Paris", "Claire"),
    ("a priest in Spain", "Father Antonio"), ("a singer in Nashville", "Rose"),
    ("a doctor in a small town in Colorado", "Dr. Miller"), ("an orphan boy in London", "Oliver"),
    ("a billionaire's son who lost everything", "James"), ("a waitress in a diner in Arizona", "Anna"),
    ("a hunter in Alaska", "Sam"), ("a librarian in Scotland", "Eleanor"),
]
PLACES = [
    "a small town that nobody visits anymore", "an abandoned hospital on a hill",
    "a lighthouse on a stormy island", "a diner on Highway 66",
    "a snowy forest in Alaska", "a tiny village in the Italian mountains",
    "a train station that closed 20 years ago", "a farmhouse with no neighbours",
    "an old castle in Germany", "a beach house in Florida",
    "a church in the middle of nowhere", "a motel on a desert road",
    "a cabin in the woods in Colorado", "a bakery in Paris",
    "a school that shut down after a fire", "a bridge that everyone avoids",
    "a cottage in Ireland by the sea", "a warehouse in Detroit",
    "a mountain cabin in Norway", "a small island in Greece",
    "an apartment building in Brooklyn", "a gas station in Nevada",
    "a forest road in Oregon", "a hospital basement in London",
]
SECRETS = [
    ("finds a letter that was written 40 years ago, but never sent", "The letter says: If you are reading this, I am already dead. But I need you to finish what I started."),
    ("finds a box buried under the floor with $500,000 and a photo of himself as a child", "On the back of the photo it says: This is not your real family."),
    ("hears a train every night at midnight, but there is no railway in town", "One night he follows the sound, and finds a train full of people who disappeared years ago."),
    ("meets a stranger who looks exactly like him", "The stranger says: I am you. I am the version of you that made the other choice."),
    ("finds a phone that rings every night at 3am, even though it has no SIM", "When he answers, a voice says: Don't go home tonight. If you go, you will not wake up."),
    ("discovers his house has a room that was never on the plans", "Inside the room is a bed, still warm, and a diary with his name on it, written by someone else."),
    ("gets a call from his own number", "His own voice on the other end says: Listen carefully. In 24 hours, everything will change."),
    ("finds a key with his name on it in an old church", "The key opens a door in a house he has never visited, but everything inside belongs to him."),
    ("meets a child who knows everything about his past", "The child says: I was there. I saw what you did. And I forgave you."),
    ("finds a video of himself on YouTube, dated 10 years in the future", "In the video, he is crying and saying: Don't trust her. She is not who she says she is."),
    ("inherits a house from a man he never met", "The will says: You lived here before. You just don't remember."),
    ("finds a wedding ring with his name inside, but he never got married", "Inside the box is a photo of a woman and a little girl, both looking exactly like people he dreams about."),
    ("sees a woman in the window across the street every night", "She waves. One day he goes to the house. It has been empty for 20 years."),
    ("finds a diary in his attic written by his mother", "The last page says: Your father is not dead. He is in the town you just left."),
    ("discovers that his best friend has been lying to him for 15 years", "The lie is not about money. It is about who really saved his life that night."),
    ("gets a letter from prison from a man who says he is his brother", "He never had a brother. Or so he thought."),
    ("finds a baby left on his doorstep with a note", "The note says: He is yours. And someone is coming for him."),
    ("hears his dead wife's voice on the radio", "She says: I am not dead. I am waiting where we first met."),
    ("finds a photo of himself at a place he has never been", "In the photo, he is holding a child, and smiling like he has never smiled before."),
    ("discovers a tunnel under his house", "The tunnel leads to a house on the other side of town, where a family is waiting for him for dinner."),
    ("finds a grave with his own name and tomorrow's date", "Someone has been digging it every night."),
    ("finds his own obituary in an old newspaper", "It says he died 5 years ago. In a car crash. In a town he never visited."),
    ("meets an old man who knows his childhood nickname", "No one alive knows that name. Except the old man who says: I am you, 50 years from now."),
    ("gets a job offer for a job that doesn't exist", "The address is his own childhood home."),
]

CHAPTER_BEATS = [
    "He discovers the secret for the first time, and thinks it is a mistake. He tries to ignore it, but he cannot sleep.",
    "He tries to tell someone. Nobody believes him. One person laughs. One person goes quiet — because they already knew.",
    "He finds a second clue that proves the first one was real. His hands start shaking. He realises this is about his family.",
    "He goes back to the place where it started. Something has changed. Something is now watching him.",
    "A stranger warns him to stop digging. The stranger knows his full name, his birthday, and what he did last summer.",
    "He finds an old photo. In the photo, he is standing next to someone he does not remember — but that person remembers him.",
    "He gets a call at night. No number. Just breathing. Then a voice says: You are getting close. Too close.",
    "He tries to run away. He packs his bag. But when he opens the door, the thing he was running from is already there.",
    "He discovers a lie his family told him for years. It was not to protect him. It was to protect someone else.",
    "He meets someone who was there that night. That person cries and says: I have been waiting 20 years to tell you the truth.",
    "He finds a door he has never seen before. Behind it is a room that looks exactly like his childhood bedroom.",
    "He realises the secret is not about the past. It is about what will happen tomorrow night.",
    "Someone follows him home. He turns around. It is someone he loves. And they say: I am sorry. I was part of it.",
    "He finds a letter with his own handwriting, but he never wrote it. It says: Do not trust anyone. Not even me.",
    "He has a dream. In the dream, he sees the ending. He wakes up sweating. The dream was not a dream.",
    "He tries to destroy the evidence. But the next morning, it is back, in the exact same place, with a new note.",
    "A child tells him the truth in one sentence. Children do not lie about this kind of thing. He finally believes.",
    "He goes to the police. The police officer looks at the evidence and says: We buried this case 15 years ago. Why are you digging it up?",
    "He finds out he has a brother, a sister, or a child he never knew about. Everything about his life was incomplete.",
    "He is given a choice: Take the money and forget, or take the truth and lose everything. He chooses the truth.",
    "He confronts the person he trusted most. That person does not deny it. They say: I did it to save you.",
    "He discovers the whole town knew. The baker, the teacher, the priest — everyone was keeping the secret.",
    "He almost gives up. He sits alone and cries. Then he remembers why he started. He stands up and keeps going.",
    "He finds a video. In the video, his younger self is saying: If you are watching this, it means I failed. You have to finish it.",
    "The secret becomes dangerous. Someone breaks into his house. Nothing is stolen. Only a message is left: STOP.",
    "He finally understands who was behind it all. It was not a stranger. It was someone who loved him.",
    "He has to make a sacrifice. To save one person, he must lose something he loves. He does it anyway.",
    "He thinks it is over. He smiles for the first time in weeks. Then his phone rings. And everything starts again, but worse.",
    "He goes to the place where it all began, to end it once and for all. He is not scared anymore. He is ready.",
    "He learns the final truth. It is bigger, sadder, and more beautiful than he ever imagined. And it changes his life forever.",
]

HOOKS = [
    "Wait for the end, this will shock you.",
    "Stop scrolling - you need to hear this.",
    "Nobody believed this would happen.",
    "This is a true American tale that nobody talks about.",
    "He thought he had lost everything. He was wrong.",
    "This story will make you cry. Watch till the end.",
    "Don't watch this alone at night.",
]

# NEW: Movie characters for dialogue
SECOND_CHARS = ["THE STRANGER", "SARAH", "OLD MAN", "THE CHILD", "OFFICER REED", "MOTHER", "BEST FRIEND"]

def make_title(hero_name, secret_text, place):
    if "letter" in secret_text: return f"The Letter {hero_name} Was Never Supposed To Read"
    if "train" in secret_text: return f"The Midnight Train {hero_name} Should Never Have Followed"
    if "phone" in secret_text or "call" in secret_text: return f"The Call That Changed {hero_name} Forever"
    if "box" in secret_text or "grave" in secret_text: return f"The Secret Buried Under {hero_name}'s House"
    if "child" in secret_text or "baby" in secret_text: return f"The Child Who Knew {hero_name}'s Secret"
    if "stranger" in secret_text: return f"The Stranger Who Looked Exactly Like {hero_name}"
    if "lighthouse" in place or "island" in place: return f"The Last Night At The Lighthouse"
    return f"The Secret {hero_name} Was Never Supposed To Find"

def build_chapter(series, chapter_num):
    hero_desc, hero_name = series["hero"]
    hero_up = hero_name.upper()
    place = series["place"]
    secret_text, secret_detail = series["secret"]
    title = series["title"]
    beat = CHAPTER_BEATS[(chapter_num - 1) % len(CHAPTER_BEATS)]
    second = random.choice(SECOND_CHARS)
    escalation = ""
    if chapter_num >= 20: escalation = " This is no longer just about him. Now, other lives are at stake too."
    if chapter_num >= 50: escalation = " He has come too far to turn back. If he stops now, everything he sacrificed will be for nothing."
    if chapter_num >= 80: escalation = " This is the final stretch. Every secret is about to come out at once."
    hook = random.choice(HOOKS)

    # === NEW: 90-SEC MOVIE SCRIPT WITH DIALOGUE (~230 words) ===
    # Structure: Hook (5s) -> Scene + Dialogue 1 (25s) -> Twist + Dialogue 2 (30s) -> Cliffhanger Dialogue (20s) -> CTA (10s)
    if chapter_num == 1:
        intro_line = f"{hook} Welcome to Sking Tales. {title} - Chapter 1."
        scene1 = f"SCENE: Night. {place}. Rain on the window. {hero_up} is alone."
        dialogue = f"""{scene1}
{hero_up}: "What is this? This... this can't be real."
{second}: "It is real. And it has been waiting for you for 40 years."
{hero_up}: "Who are you? How do you know my name? How do you know where I live?"
{second}: "I knew your father. And I know what he hid. {secret_detail}"
{hero_up}: "No. My father is gone. You're lying. Tell me the truth!"
{second}: "I am telling you the truth. That is why you are in danger now."
{hero_up}: "Danger? From who? From what?"
{second}: "From the people who have been watching you since you were a child."
NARRATOR: {hero_name} froze. {beat}{escalation}
{hero_up}: "Wait... if what you say is true... then everything I believed about my life was a lie?"
{second}: "Not everything. But the most important part... yes."
{hero_up}: "Then I need to know. I need to know everything. Tonight."
{second}: "No. Not tonight. Tomorrow night. At midnight. Come alone. And {hero_name}... do not tell anyone."
{hero_up}: "Why not? Why can't I tell anyone?"
{second}: "Because the person you trust the most... is the one who has been hiding this from you."
NARRATOR: And then... the phone rang. It was his own number calling him."""
    else:
        intro_line = f"Welcome back to Sking Tales. {title} - Chapter {chapter_num}. If you missed Chapter {chapter_num-1}, go watch it first."
        scene1 = f"SCENE: Next night. Same place. {place}. {hero_up} is back, and he is not alone."
        dialogue = f"""{scene1}
{hero_up}: "I came. Like you said. Alone. Now talk. What did you mean last night?"
{second}: "You did not come alone, {hero_name}. Someone followed you. Look behind you."
{hero_up}: "What? Who? ... No one is there. Stop playing games with me!"
{second}: "I'm not playing. {beat}"
{hero_up}: "So it's true? All of it? {secret_text}?"
{second}: "Yes. And it gets worse. {escalation.strip()}"
{hero_up}: "Worse? How can it get worse than this? Tell me!"
{second}: "Because what you found was only the beginning. There is a second part. And they will kill to keep it hidden."
{hero_up}: "Let them try. I have already lost everything. I have nothing left to lose."
{second}: "You do. You have me. And if you keep digging... you will lose me too."
{hero_up}: "Then help me. Please. I can't do this alone."
{second}: "I will help you. But you have to promise me one thing. Whatever you find tomorrow... do not go home."
{hero_up}: "Why? What is waiting for me at home?"
{second}: "Open the door tomorrow... and you will see. And you will never be the same again."
NARRATOR: {hero_name} looked at the door. His hands were shaking. And then someone knocked from the other side."""

    script = f"""{intro_line}

{dialogue}

Follow Sking Tales NOW, because Chapter {chapter_num+1} comes tomorrow and you will not believe what happens next. Comment 'CHAPTER {chapter_num+1}' if you want it fast.
""".strip()

    yt_desc = f"""{title} - Chapter {chapter_num} | American / European Emotional Tale | Sking Tales | ~90 sec

{hero_desc} in {place} {secret_text}.

Welcome to Sking Tales - Emotional, movie-style stories from America & Europe. New chapter every day. Characters talk, secrets unfold.

Follow for Chapter {chapter_num+1} tomorrow.

#Shorts #SkingTales #StoryTime #EmotionalStory #AmericanTales #DarkTales #Viral #StoryTeller
"""
    tiktok_caption = f"""{title} - Chapter {chapter_num} 😱 | ~90 sec movie story

{hero_desc} in {place} {secret_text}.

Wait for Chapter {chapter_num+1} tomorrow... You won't believe the twist 👀

Follow @SkingTales for Chapter {chapter_num+1}

#SkingTales #StoryTime #EmotionalStory #AmericanTales #DarkTales #Viral #FYP #ForYou #StoryTeller #PlotTwist #SadStory
"""
    # Word count for your check: ~230 words = ~90 sec at 150 wpm
    word_count = len(script.split())
    return {
        "niche": "American / European Emotional Tale",
        "title": f"{title} - Chapter {chapter_num} | Sking Tales",
        "original_title": title, "chapter": chapter_num,
        "hero": hero_desc, "place": place,
        "idea": f"{hero_desc} in {place} {secret_text}.",
        "detail": secret_detail, "beat": beat,
        "script": script, "part1": script,
        "word_count": word_count, "duration_estimate_sec": round(word_count / 150 * 60),
        "description": yt_desc,
        "hashtags": "#Shorts #SkingTales #StoryTime #EmotionalStory #AmericanTales #DarkTales #Viral",
        "tiktok_caption": tiktok_caption, "tiktok_title": f"{title} - Chapter {chapter_num} | Sking Tales",
        "thumbnail": f"THUMBNAIL TEXT (big yellow on black):\n\"{title.upper()[:28]}... CH {chapter_num}\"\n+ Dark town / lonely man / shocked face",
        "voiceover": f"VOICEOVER - Read slowly with emotion, act out the dialogue with 2 voices:\n\n{script}",
        "checklist": "1) Copy Script -> CapCut Text to Speech (use 2 voices for dialogue) 2) Add video + Captions 3) Export ONCE 4) Post to YouTube with YT Title 5) Post SAME video to TikTok with TikTok Caption"
    }

def new_series():
    h = random.choice(HEROES); p = random.choice(PLACES); s = random.choice(SECRETS)
    title = make_title(h[1], s[0], p)
    series = {"title": title, "hero": h, "place": p, "secret": s, "current_chapter": 1, "chapters": [], "status": "active", "created_at": lagos_now().isoformat()}
    ch = build_chapter(series, 1)
    series["chapters"].append(ch)
    all_series = []
    if os.path.exists(SERIES_FILE):
        try:
            with open(SERIES_FILE, encoding="utf-8") as f: all_series = json.load(f).get("series", [])
        except: all_series = []
    all_series.append(series)
    with open(SERIES_FILE,"w",encoding="utf-8") as f: json.dump({"series": all_series}, f, indent=2, ensure_ascii=False)
    return series, ch

def load_series():
    try:
        with open(SERIES_FILE, encoding="utf-8") as f: return json.load(f).get("series", [])
    except: return []

def save_all_series(all_series):
    with open(SERIES_FILE,"w",encoding="utf-8") as f: json.dump({"series": all_series}, f, indent=2, ensure_ascii=False)

def generate_batch(n=5):
    ideas = []
    for _ in range(n):
        _, ch = new_series()
        ideas.append(ch)
    out = {"generated_at_lagos": lagos_now().isoformat(), "total": len(ideas), "ideas": ideas, "channel": CHANNEL_NAME}
    with open("ideas.json","w",encoding="utf-8") as f: json.dump(out,f,indent=2,ensure_ascii=False)
    with STATE_LOCK: STATE["ideas"]=out
    return out

def _run_bg():
    with STATE_LOCK: STATE["running"]=True; STATE["error"]=None
    try:
        generate_batch(5)
        with STATE_LOCK: STATE["last_run"]=lagos_now().isoformat()
    except Exception as e:
        with STATE_LOCK: STATE["error"]=str(e)
    finally:
        with STATE_LOCK: STATE["running"]=False

def send_daily_email():
    all_series = load_series()
    active = [s for s in all_series if s.get("status")=="active"]
    if active:
        series = active[-1]
        nxt = series["current_chapter"] + 1
        series["current_chapter"] = nxt
        ch = build_chapter(series, nxt)
        series["chapters"].append(ch)
        save_all_series(all_series)
        ideas = [ch]
    else:
        data = generate_batch(5); ideas = data.get("ideas", [])
    site_url = os.environ.get("SITE_URL", "Open your Render link")
    body = f"Hi Samson,\n\nYour Sking Tales - Next Chapter Today - {lagos_now().strftime('%Y-%m-%d')}\n1 video = Post to YouTube + TikTok\nYour Studio: {site_url}\n\n"
    for idx, j in enumerate(ideas, 1):
        body += f"\n=== VIDEO {idx}: {j['title']} ===\nIDEA: {j['idea']}\n\nSCRIPT:\n{j['script']}\n\nYOUTUBE:\n{j['description']}\n\nTIKTOK:\n{j['tiktok_caption']}\n\n"
    body += "\nCapCut: Paste Script -> Text to Speech (2 voices) -> Add video + Captions -> Export -> Post to YouTube + TikTok\n"
    user = os.environ.get("EMAIL_USER"); pw = os.environ.get("EMAIL_PASS"); to = os.environ.get("EMAIL_TO","samkinsonlog@gmail.com")
    if not user or not pw: return "EMAIL_USER / EMAIL_PASS not set in Render."
    msg = MIMEText(body); msg["Subject"]=f"🎬 Sking Tales - Next Chapter - {lagos_now().strftime('%Y-%m-%d')}"; msg["From"]=user; msg["To"]=to
    with smtplib.SMTP_SSL("smtp.gmail.com",465) as s:
        s.login(user,pw); s.sendmail(user,[to],msg.as_string())
    return f"Sent {len(ideas)} Sking Tales chapters to {to}"

HTML = """
<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sking Tales Studio - Endless Series</title>
<style>body{font-family:Arial,sans-serif;background:#0f1115;color:#fff;margin:0;padding:16px}h1{font-size:24px}button{background:#ff0000;color:#fff;border:0;padding:14px 20px;font-size:18px;border-radius:10px;width:100%;cursor:pointer;margin-top:10px}.green{background:#00c853}.blue{background:#2196f3}.orange{background:#ff9800;color:#000}.purple{background:#673ab7}.black{background:#000;border:2px solid #fff}.card{background:#1c1f26;padding:14px;border-radius:12px;margin-top:14px}.tag{background:#ff9800;color:#000;padding:2px 8px;border-radius:20px;font-size:12px;font-weight:bold}.muted{color:#aaa}textarea{width:100%;height:280px;background:#111;color:#fff;border:1px solid #333;border-radius:8px;padding:10px}select{width:100%;padding:12px;font-size:16px;border-radius:8px;background:#1c1f26;color:#fff}.tabbar{display:flex;gap:8px;margin-top:12px}.tabbar button{padding:10px;font-size:15px}.tabbar button.active{background:#fff;color:#000}.warn{background:#3a2a00;border:2px solid #ff9800;padding:12px;border-radius:10px;margin-top:12px}.big{font-size:20px;font-weight:bold}</style></head>
<body><h1>🎬 Sking Tales Studio</h1><p class="muted">American / European Movie Tales | Endless Series | ~90 sec per chapter | YouTube Shorts (max 3 min) + TikTok (max 10 min)</p>
<div class="warn">✅ <b>How It Works NOW:</b><br>1) <b>START NEW SERIES</b> = New hero, Chapter 1<br>2) <b>NEXT CHAPTER</b> = SAME hero, SAME story<br>3) <b>Your story is SAVED in this browser</b> — refresh, close tab, come back, it is still here until you press END SERIES or START NEW SERIES.<br>⚠️ DO NOT press START NEW SERIES while series is still going.</div>
<div class="tabbar"><button id="tabHome" class="active" onclick="showTab('home')">🏠 CURRENT SERIES</button><button id="tabSaved" onclick="showTab('saved')">📂 ALL SERIES (<span id="savedCount">0</span>)</button></div>
<div id="view-home">
<div class="card" id="seriesInfo"><span class="muted">No active series yet. Press START NEW SERIES.</span></div>
<button onclick="startSeries()">🆕 START NEW SERIES - Chapter 1</button>
<button class="green" onclick="nextChapter()">➡️ NEXT CHAPTER - Continue SAME Story</button>
<button class="orange" onclick="endSeries()">🏁 END SERIES - Finish This Story</button>
<button class="blue" onclick="sendDigest()">📧 EMAIL ME NEXT CHAPTER</button>
<p id="status" class="muted">Loading...</p>
<div id="out"></div>
</div>
<div id="view-saved" style="display:none"><button onclick="showTab('home')">⬅ BACK</button><div id="savedOut"></div></div>
<script>
let CURRENT=null; let CURRENT_SERIES=null;
const LS_KEY='sking_tales_saved_v2';
function saveToLocal(){ try{ localStorage.setItem(LS_KEY, JSON.stringify({series:CURRENT_SERIES, current:CURRENT, savedAt:new Date().toISOString()})); }catch(e){} }
function loadFromLocal(){ try{ let raw=localStorage.getItem(LS_KEY); if(!raw) return false; let d=JSON.parse(raw); if(!d || !d.series) return false; CURRENT_SERIES=d.series; CURRENT=d.current; return true; }catch(e){ return false; } }
function clearLocal(){ try{ localStorage.removeItem(LS_KEY); }catch(e){} }
function showTab(n){document.getElementById('view-home').style.display=n==='home'?'block':'none';document.getElementById('view-saved').style.display=n==='saved'?'block':'none';document.getElementById('tabHome').classList.toggle('active',n==='home');document.getElementById('tabSaved').classList.toggle('active',n==='saved');if(n==='saved')viewSaved();}
async function startSeries(){if(CURRENT_SERIES && CURRENT_SERIES.status==='active'){if(!confirm('You already have an ACTIVE series: '+CURRENT_SERIES.title+' - Chapter '+CURRENT_SERIES.current_chapter+'. Start a NEW one? This will end the old one.')) return;}document.getElementById('status').innerText='Starting new series...';let d=await (await fetch('/api/start-series',{method:'POST'})).json();CURRENT_SERIES=d.series;CURRENT={ideas:[d.chapter]};saveToLocal();render();document.getElementById('status').innerText='New Series Started! Chapter 1 ready. Saved in browser.';}
async function nextChapter(){if(!CURRENT_SERIES){alert('Start a series first!');return;}document.getElementById('status').innerText='Generating next chapter...';let d=await (await fetch('/api/next-chapter',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({title:CURRENT_SERIES.title})})).json();if(!d.ok){alert(d.error||'Error');return;}CURRENT_SERIES=d.series;CURRENT={ideas:[d.chapter]};saveToLocal();render();document.getElementById('status').innerText='Chapter '+d.chapter.chapter+' ready! Saved!';}
async function endSeries(){if(!CURRENT_SERIES){alert('No active series');return;}if(!confirm('End this series at Chapter '+CURRENT_SERIES.current_chapter+'? You can still see it in ALL SERIES.')) return;await fetch('/api/end-series',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({title:CURRENT_SERIES.title})});CURRENT_SERIES.status='ended';saveToLocal();document.getElementById('status').innerText='Series ended. You can now start a new one.';render();}
async function sendDigest(){document.getElementById('status').innerText='Sending email...';let r=await (await fetch('/send-digest')).json();alert(r.result||'Sent!');document.getElementById('status').innerText=r.result||'Sent';}
function render(){if(!CURRENT) return;let s=CURRENT_SERIES;document.getElementById('seriesInfo').innerHTML='<span class="tag">ACTIVE SERIES \\u2022 Chapter '+s.current_chapter+' / 100+</span><br><span class="big">'+s.title+'</span><br><span class="muted">'+s.hero[0]+' in '+s.place+'</span><br><span class="muted">Secret: '+s.secret[0]+'</span><br><span style="color:#00ff88">\\u2705 Saved in browser - safe on refresh</span>';let j=CURRENT.ideas[0];let h='<div class="card"><span class="tag">Chapter '+j.chapter+' \\u2022 ~'+(j.duration_estimate_sec||90)+' sec \\u2022 '+ (j.word_count||'') +' words \\u2022 YT + TikTok</span><br><b style="font-size:19px">'+j.title+'</b><br><span class="muted">'+j.idea+'</span><br><br><b>\\ud83c\\udfac MOVIE SCRIPT - Chapter '+j.chapter+' (Characters Talk):</b><textarea id="script-0">'+j.script+'</textarea><button class="green" onclick="copyText(\\'script-0\\')">\\ud83d\\udccb Copy Chapter Script For CapCut</button><b>\\u25b6\\ufe0f YOUTUBE:</b><textarea id="desc-0">'+j.description+'</textarea><button onclick="copyText(\\'desc-0\\')">\\ud83d\\udccb Copy YouTube Description</button><b>\\ud83c\\udfb5 TIKTOK CAPTION:</b><textarea id="tiktok-0" style="background:#000;border:2px solid #ff0050">'+j.tiktok_caption+'</textarea><button class="black" onclick="copyText(\\'tiktok-0\\')">\\ud83d\\udccb Copy TikTok Caption</button><b>#\\ufe0f\\u20e3 HASHTAGS:</b><textarea id="hash-0" style="height:60px">'+j.hashtags+'</textarea><button onclick="copyText(\\'hash-0\\')">\\ud83d\\udccb Copy Hashtags</button><b>\\ud83d\\uddbc\\ufe0f THUMBNAIL:</b><textarea id="thumb-0" style="height:80px">'+j.thumbnail+'</textarea><button class="orange" onclick="copyText(\\'thumb-0\\')">\\ud83d\\udccb Copy Thumbnail</button></div>';document.getElementById('out').innerHTML=h;}
async function copyText(id){let ta=document.getElementById(id);try{ await navigator.clipboard.writeText(ta.value); alert('Copied! Paste into CapCut / YouTube / TikTok. Your story is still saved.'); }catch(e){ ta.select(); document.execCommand('copy'); alert('Copied!'); }}
async function load(){
  // 1) FIRST try localStorage - instant, survives refresh even if Render restarts
  if(loadFromLocal() && CURRENT_SERIES && CURRENT_SERIES.status==='active'){
    render(); document.getElementById('status').innerText='Restored from saved: '+CURRENT_SERIES.title+' - Chapter '+CURRENT_SERIES.current_chapter+' (refresh safe)';
    // Also sync saved count in background
    try{ let d=await (await fetch('/api/series')).json(); document.getElementById('savedCount').innerText=(d.series||[]).length; }catch(e){}
    return;
  }
  // 2) Fallback to server
  let d=await (await fetch('/api/series')).json();let list=d.series||[];let active=list.filter(x=>x.status==='active');document.getElementById('savedCount').innerText=list.length;if(active.length){CURRENT_SERIES=active[active.length-1];let last=CURRENT_SERIES.chapters[CURRENT_SERIES.chapters.length-1];CURRENT={ideas:[last]};saveToLocal();render();document.getElementById('status').innerText='Resumed: '+CURRENT_SERIES.title+' - Chapter '+CURRENT_SERIES.current_chapter;}
}
async function viewSaved(){let d=await (await fetch('/api/series')).json();let list=d.series||[];if(!list.length){document.getElementById('savedOut').innerHTML='<p>No series yet. Your current series is saved in this browser.</p>';return;}let h='';list.forEach((s,i)=>{h+='<div class="card"><b>'+s.title+'</b> — '+s.status+' \\u2022 '+s.chapters.length+' chapters<br><span class="muted">'+s.hero[0]+' in '+s.place+'</span><br>';s.chapters.forEach((c)=>{h+='<textarea style="height:140px">CH '+c.chapter+': '+c.script+'</textarea>';});h+='</div>';});document.getElementById('savedOut').innerHTML=h;}
load();
</script></body></html>
"""

@app.route("/")
def home(): return render_template_string(HTML)
@app.route("/status")
def status():
    with STATE_LOCK: return jsonify({"running": STATE["running"], "last_run": STATE["last_run"], "error": STATE["error"]})
@app.route("/api/series")
def api_series(): return jsonify({"series": load_series()})
@app.route("/api/start-series", methods=["POST"])
def api_start():
    series, ch = new_series()
    return jsonify({"series": series, "chapter": ch})
@app.route("/api/next-chapter", methods=["POST"])
def api_next():
    data = request.get_json(force=True, silent=True) or {}
    title = data.get("title")
    all_series = load_series()
    target = None
    for s in reversed(all_series):
        if title and s["title"]==title and s.get("status")=="active": target=s; break
    if not target:
        for s in reversed(all_series):
            if s.get("status")=="active": target=s; break
    if not target: return jsonify({"ok": False, "error": "No active series. Start a new series first."})
    nxt = target["current_chapter"] + 1
    if nxt > 200: return jsonify({"ok": False, "error": "Series reached 200 chapters. End it and start a new one!"})
    target["current_chapter"] = nxt
    ch = build_chapter(target, nxt)
    target["chapters"].append(ch)
    save_all_series(all_series)
    return jsonify({"ok": True, "series": target, "chapter": ch})
@app.route("/api/end-series", methods=["POST"])
def api_end():
    data = request.get_json(force=True, silent=True) or {}
    title = data.get("title")
    all_series = load_series()
    for s in reversed(all_series):
        if (not title or s["title"]==title) and s.get("status")=="active":
            s["status"]="ended"; break
    save_all_series(all_series)
    return jsonify({"ok": True})
@app.route("/api/generate-one")
def gen_one():
    _, ch = new_series(); return jsonify({"idea": ch})
@app.route("/run", methods=["POST"])
def run():
    with STATE_LOCK:
        if STATE["running"]: return jsonify({"ok": False})
    th = threading.Thread(target=_run_bg, daemon=True); th.start()
    return jsonify({"ok": True})
@app.route("/send-digest")
def send_digest_route():
    try:
        result = send_daily_email(); return jsonify({"ok": True, "result": result})
    except Exception as e: return jsonify({"ok": False, "result": str(e)})
@app.route("/save", methods=["POST"])
def save():
    try:
        data = request.get_json(force=True); new_ideas = data.get("ideas", []); existing=[]
        if os.path.exists(SAVED_FILE):
            try:
                with open(SAVED_FILE, encoding="utf-8") as f: existing=json.load(f).get("saved_list",[])
            except: existing=[]
        for nj in new_ideas:
            dup = any(e.get("title")==nj.get("title") for e in existing)
            if not dup: existing.append(nj)
        with open(SAVED_FILE,"w",encoding="utf-8") as f: json.dump({"saved_list": existing}, f, indent=2, ensure_ascii=False)
        return jsonify({"ok": True, "count": len(existing)})
    except Exception as e: return jsonify({"ok": False, "error": str(e)})
@app.route("/saved")
def get_saved():
    try:
        with open(SAVED_FILE, encoding="utf-8") as f: return jsonify({"saved_list": json.load(f).get("saved_list",[])})
    except: return jsonify({"saved_list": []})
@app.route("/health")
def health(): return jsonify({"ok": True})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
