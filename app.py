# sking_tales_studio.py - Sking Tales - v2.1 FULL FIXED
# FIXED: Old series crash, Chapter 2 not showing, End Series not saving
# 8 DIFFERENT STORY ENGINES - No more "40-year secret + stranger" in every tale
# 1 Tale = 1 Genre, 1 to 100+ Chapters, ~90 sec each. Same hero, same story, never resets.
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

# ============================================================
# 8 STORY ENGINES - EACH ONE IS A DIFFERENT WORLD
# ============================================================
STORY_ENGINES = [
{
 "genre": "Forbidden Love",
 "tag": "Love / Romance / Heartbreak",
 "heroes": [("a poor baker in a small French village", "Luc"), ("a young nurse in London", "Sophie"), ("a fisherman in Norway", "Erik"), ("a singer in Nashville", "Rose"), ("a librarian in Scotland", "Eleanor")],
 "places": ["a tiny village in the Italian mountains", "a bakery in Paris", "a beach house in Florida", "a cottage in Ireland by the sea", "a small island in Greece"],
 "second": ["MOTHER", "FATHER", "HER BROTHER", "HIS BEST FRIEND", "THE RICH FIANCE"],
 "premise": "falls in love with someone their family has forbidden them to love",
 "detail": "Her family has already chosen someone else for her. If they are caught together, they will lose everything.",
 "titles": ["The Love {hero} Was Forbidden To Have", "She Was Engaged To Another Man", "They Met In Secret Every Night"],
 "beats": [
   "They meet by accident. One look. Both know something has changed, but both pretend it hasn't.",
   "They meet again. This time on purpose. They talk for hours and don't want to leave.",
   "Her family announces her engagement to a rich man she doesn't love. She cries all night.",
   "He decides to fight for her. He goes to her house to tell the truth. Her father opens the door.",
   "They start meeting in secret - in the old bakery, by the river, after midnight. One kiss changes everything.",
   "Someone sees them together. By morning, the whole village knows. Her family is furious.",
   "She is locked in her room. He waits outside in the rain all night, hoping she will come to the window.",
   "Her fiance finds out. He doesn't shout. He smiles and says: I will destroy him. Quietly.",
   "She has to choose: obey her family and marry rich, or run away with the man she loves and have nothing.",
   "He loses his job because her family paid his boss to fire him. He is now poor and humiliated.",
   "She runs away in the middle of the night with only a small bag. She knocks on his door. He is shocked.",
   "They try to start a new life in another town. No money. No family. Only each other. And it is hard.",
   "Her mother comes to visit in secret. She cries and says: Come home. Your father is sick. It is your fault.",
   "He tells her to go back. She says: If I go back, I will never see you again. He says: Then don't go.",
   "The rich fiance offers him money to leave town forever. A lot of money. Enough to change his life. He refuses.",
   "She finds out she is pregnant. Now the secret is not just about love. It is about a child.",
   "Her family finally finds them. There is a huge fight in front of everyone. She stands in front of him and says: Enough.",
   "He proposes with a ring he made himself. No diamond. No money. Just a promise. She says yes and cries.",
   "Her father gets sick. She has to decide: forgive the family that hurt her, or let them suffer alone.",
   "In the end, love doesn't fix everything. But they are still together. And that is enough.",
 ],
},
{
 "genre": "Envy / Best Friend Betrayal",
 "tag": "Envy / Deceit / Betrayal",
 "heroes": [("a young chef in New York", "Daniel"), ("a college girl in Boston", "Lily"), ("a firefighter in California", "Ryan"), ("a teacher in Italy", "Maria"), ("a taxi driver in Berlin", "Hans")],
 "places": ["an apartment building in Brooklyn", "a diner on Highway 66", "a school that shut down after a fire", "a bakery in Paris", "a warehouse in Detroit"],
 "second": ["BEST FRIEND", "THE BOSS", "HIS SISTER", "HER BOYFRIEND", "THE RIVAL"],
 "premise": "is betrayed by their best friend who is secretly jealous of them",
 "detail": "The best friend smiled to their face for 10 years, while secretly stealing their ideas, their money, and their lover.",
 "titles": ["My Best Friend Was My Enemy For 10 Years", "He Smiled To My Face And Stole My Life", "The Betrayal That Ruined {hero}"],
 "beats": [
   "Best friends since childhood. They shared everything - food, secrets, dreams. Everyone envied their friendship.",
   "He gets a big opportunity - a promotion, a record deal, a scholarship. His best friend says: I'm so happy for you. But his eyes say something else.",
   "Small things start going wrong. His ideas are stolen at work. Someone tells his boss a lie about him.",
   "His girlfriend starts acting strange. She is texting someone late at night. He checks. It is his best friend.",
   "He finds messages. His best friend has been telling everyone he is a liar, a thief, a fake. For years.",
   "He confronts his best friend. The friend laughs and says: You always had everything. I had nothing. I was tired of watching you win.",
   "He loses his job. He loses his girlfriend. He loses his apartment. All in one week. All because of one person.",
   "He is alone. No one believes him. People think HE is the jealous one. He starts to doubt himself.",
   "He finds proof - old emails, old photos, a voice recording. The truth is worse than he thought.",
   "He decides not to take revenge with violence. He will take revenge with success. He will build something bigger.",
   "He starts from zero. Small room. No money. He works day and night while his ex-friend is living his old life.",
   "His ex-friend tries to sabotage him again. This time, he is ready. He records everything.",
   "The girlfriend comes back crying. She says: I made a mistake. He lied to me too. He says: Too late.",
   "Everyone finally sees the truth. The best friend is exposed in front of everyone. No one wants to talk to him anymore.",
   "He forgives, but he never forgets. He says: I forgive you, but you will never be my friend again.",
   "His new business succeeds. The same people who laughed at him now want to work for him.",
   "His ex-friend begs for a job. He looks at him and says: I will help you. But not as a friend. As a stranger.",
   "He learns the hardest lesson: Sometimes the person who hugs you the tightest is the one holding the knife.",
   "He meets a new friend. This time, a real one. Someone who celebrates his wins, not envies them.",
   "He is finally happy. Not because he got revenge. Because he got free.",
 ],
},
{
 "genre": "Fall To Rise / Failure To Success",
 "tag": "Failure / Misfortune / Success / Comeback",
 "heroes": [("a billionaire's son who lost everything", "James"), ("a single mother in New York", "Emma"), ("a farmer in Kansas", "John"), ("a boxer who lost his last fight", "Marcus"), ("a waitress in a diner in Arizona", "Anna")],
 "places": ["a farmhouse with no neighbours", "a motel on a desert road", "a gas station in Nevada", "a small town that nobody visits anymore", "a diner on Highway 66"],
 "second": ["OLD COACH", "LANDLORD", "HIS MOTHER", "THE BANK MANAGER", "A KIND STRANGER"],
 "premise": "loses everything in one terrible year and must rebuild from zero",
 "detail": "Bankrupt. Divorced. Homeless. Everyone who praised him before now laughs at him. Only one person still believes in him.",
 "titles": ["From Millionaire To Homeless In One Year", "Everyone Laughed At {hero} - Until He Came Back", "He Lost Everything - Then Built It Again"],
 "beats": [
   "He had everything - money, house, car, respect. Then one bad decision destroyed it all in one night.",
   "The bank takes his house. His wife leaves. His friends stop picking up his calls. His phone goes silent.",
   "He sleeps in his car for the first time. It is cold. He cries. He thinks about giving up.",
   "He gets a small job - washing dishes, cleaning floors, driving a taxi. People who once begged him for money now ignore him.",
   "He is humiliated every day. A former employee becomes his boss. The boss enjoys it.",
   "He meets an old man who tells him: Failure is not the end. Quitting is the end. He doesn't believe him at first.",
   "He starts saving $5 a day. Then $10. He writes his plan on a piece of paper torn from a notebook.",
   "His first business fails again. He loses the little money he saved. He sits on the floor and wants to quit.",
   "His mother calls. She says: I sold my jewellery. Take this money. Start again. He cries and refuses, then accepts.",
   "He tries again, but smarter this time. No pride. No big office. Just hard work, every single day.",
   "Slowly, people start to notice. One customer. Then ten. Then a hundred. Word spreads.",
   "His old friends come back, pretending they never left. He smiles and says: I remember who was here when I had nothing.",
   "The bank that took his house now wants to give him a loan. He says: No thanks. I will build it without you.",
   "He buys back his old house. He stands in front of it and cries. Not because he is rich again. Because he survived.",
   "He hires the people who helped him when he was broke. He pays them double. He says: Loyalty is more expensive than money.",
   "He becomes more successful than before. But this time, he is humble. He knows how fast it can disappear.",
   "He starts helping other people who lost everything. He tells them: I was you. Don't give up.",
   "His ex-wife comes back. She says: I made a mistake. He says: You didn't make a mistake. You showed me who you are.",
   "He is not the same man anymore. He lost money, but he found himself. And that was worth more.",
   "Success is not about never falling. It is about standing up one more time than you fall.",
 ],
},
{
 "genre": "Family War / Inheritance Battle",
 "tag": "Family / Greed / Battle / Drama",
 "heroes": [("the eldest son of a farmer in Kansas", "John"), ("a daughter who left home 10 years ago", "Claire"), ("a youngest son nobody takes seriously", "Alex"), ("a widow in Ireland", "Grace"), ("a baker's daughter in Italy", "Maria")],
 "places": ["a farmhouse with no neighbours", "a bakery in Paris", "a cottage in Ireland by the sea", "a small town that nobody visits anymore", "an old castle in Germany"],
 "second": ["BROTHER", "SISTER", "THE LAWYER", "MOTHER", "THE NEIGHBOUR"],
 "premise": "must fight their own family for the house, farm, or business their father left behind",
 "detail": "The will is missing. The siblings are fighting. One of them forged a signature. And the family will never be the same again.",
 "titles": ["My Own Brother Stole My Father's Farm", "The Will That Tore Our Family Apart", "Siblings At War Over One House"],
 "beats": [
   "Father dies. The whole family gathers for the funeral. Everyone is crying. But one person is already thinking about money.",
   "The lawyer reads the will. Silence. The farm goes to... no one. The will is missing. Or someone hid it.",
   "Brother says: I took care of father. I deserve the farm. Sister says: You took his money too. Don't lie.",
   "Old arguments come back. Who was loved more? Who was forgotten? Who left? Who stayed? All of it explodes.",
   "He finds father's old diary. In it, father wrote: I love all my children. But only one of them loved me without wanting something.",
   "Sister hires a lawyer. Brother hires a lawyer. The family that used to eat together now only talks through lawyers.",
   "Mother is caught in the middle. She cries every night. She says: Your father would be ashamed of you all.",
   "He tries to make peace. He offers to share the farm equally. Brother says: No. I want it all. I earned it.",
   "Someone breaks into the farmhouse at night. Papers are missing. Someone is trying to erase proof.",
   "He finds the real will hidden inside an old Bible. It says something nobody expected. Not even him.",
   "The court case begins. Brother against sister. Sister against brother. Mother watches, broken.",
   "In court, secrets come out. Who stole money. Who lied. Who never visited father when he was sick.",
   "He wins the case. But he feels empty. He looks at his brother and sees a stranger.",
   "He does something shocking: He gives the farm back. He says: I don't want a farm that cost me my family.",
   "Brother breaks down and cries. He says: I was jealous of you since we were children. I thought father loved you more.",
   "They sit together for the first time in years. No lawyers. No papers. Just two brothers, and a lot of pain.",
   "They decide to run the farm together. Not as enemies. As brothers. It is hard, but they try.",
   "Sister comes back too. She apologises. She says: I was angry because I felt forgotten. Not because of money.",
   "Mother smiles for the first time since father died. She says: This is what your father wanted. Not the farm. The family.",
   "In the end, they didn't win a farm. They won each other back. And that was the real inheritance.",
 ],
},
{
 "genre": "Battle / Brothers In War",
 "tag": "Battle / War / Loyalty / Sacrifice",
 "heroes": [("a retired soldier in Ohio", "Michael"), ("a young medic in the army", "Sam"), ("a firefighter in California", "Ryan"), ("a homeless veteran in Los Angeles", "David"), ("a brother who enlisted to protect his younger brother", "Tom")],
 "places": ["a snowy forest in Alaska", "a small town that nobody visits anymore", "a bridge that everyone avoids", "a hospital basement in London", "a farmhouse with no neighbours"],
 "second": ["SERGEANT", "HIS BROTHER", "THE MEDIC", "THE ENEMY SOLDIER", "HIS WIFE BACK HOME"],
 "premise": "must survive a battle that will test loyalty, courage, and brotherhood",
 "detail": "Two brothers went to war together. Only one was supposed to come home. But a promise made in childhood changes everything.",
 "titles": ["Two Brothers Went To War - Only One Was Supposed To Return", "He Carried His Brother 10 Miles Through Enemy Fire", "The Promise That Saved {hero} In Battle"],
 "beats": [
   "Two brothers. One promise: No matter what happens, we come home together. They shake hands and enlist.",
   "Training is brutal. The younger brother wants to quit. The older brother says: I will carry you if I have to.",
   "They are sent to the front. First night. Gunfire. Fear. The younger brother cries. The older pretends not to be scared.",
   "Their unit is ambushed. Chaos. Smoke. Screaming. The younger brother is hit. He falls.",
   "He drags his brother behind a wall while bullets fly over their heads. His hands are shaking, but he doesn't stop.",
   "The radio is dead. No help coming. They are alone. He has to decide: stay and die, or run and live.",
   "He stays. He bandages his brother with his own shirt. He says: You are not dying here. Not today.",
   "Enemy soldiers approach. He has only 3 bullets left. He thinks about his mother. He thinks about home.",
   "A medic risks his life to reach them. He is shot in the leg but keeps crawling. He says: I got you, brother.",
   "They carry the wounded brother for 10 miles through the night. No food. No water. Only willpower.",
   "The younger brother wakes up and says: Leave me. Save yourself. The older says: Shut up. We made a promise.",
   "They are rescued at dawn. The younger brother is alive. The older collapses from exhaustion and blood loss.",
   "Back home, the younger brother visits his brother in the hospital every day. He says: You saved me. Now I will save you.",
   "The older brother has nightmares. He doesn't talk about the war. He only says: I did what any brother would do.",
   "Years later, they go back to the battlefield together. They stand where they almost died, and they cry together.",
   "They meet the medic who saved them. He is old now. They hug him like a brother. Because he is.",
   "The younger brother names his son after his older brother. He says: You will carry a hero's name.",
   "They learn that true courage is not about not being afraid. It is about being afraid and staying anyway.",
   "War took many things from them. But it could not take their brotherhood. That was stronger than war.",
   "At the end, they sit on a porch, old men now, watching the sunset. And one says: We kept the promise. We came home together.",
 ],
},
{
 "genre": "Misfortune / One Night That Changed Everything",
 "tag": "Misfortune / Accident / Guilt / Redemption",
 "heroes": [("a taxi driver in Berlin", "Hans"), ("a doctor in a small town in Colorado", "Dr. Miller"), ("a school teacher in Italy", "Maria"), ("a retired soldier in Ohio", "Michael"), ("a teenage boy in Chicago", "Alex")],
 "places": ["a forest road in Oregon", "a bridge that everyone avoids", "a motel on a desert road", "a hospital basement in London", "a train station that closed 20 years ago"],
 "second": ["THE VICTIM'S MOTHER", "OFFICER REED", "THE LAWYER", "HIS WIFE", "A KIND STRANGER"],
 "premise": "causes a terrible accident one night and must live with the guilt and make it right",
 "detail": "One rainy night. One wrong turn. One life changed forever. He didn't mean to do it. But sorry is not enough.",
 "titles": ["One Rainy Night Ruined Two Families", "He Didn't Mean To Do It - But He Did", "The Accident {hero} Can Never Forget"],
 "beats": [
   "It was a normal night. Rain. Tired. He just wanted to get home. He looked at his phone for one second. One second.",
   "Crash. Silence. Then screaming. He gets out of the car. His legs are shaking. He sees what he has done.",
   "An ambulance. Police. Lights. He sits on the road in the rain, crying, saying: I didn't mean to. I swear.",
   "The other family loses someone they love. A mother. A son. A daughter. A life that will never come back.",
   "He is not sent to prison, but he is sent to a worse prison: guilt. He cannot sleep. He cannot eat. He cannot drive.",
   "His wife says: It was an accident. He says: Tell that to the mother who will never hug her son again.",
   "He goes to the victim's house to apologise. The mother opens the door. She looks at him. She slams the door.",
   "He loses his job. He loses his friends. People whisper when he walks by. He deserves it, he thinks.",
   "He starts going to the victim's grave every Sunday. He cleans it. He leaves flowers. No one knows it is him.",
   "One day, the victim's mother sees him at the grave. She says: Why do you come here? He says: Because I owe him my life.",
   "She doesn't forgive him. Not yet. But she doesn't tell him to leave either. That is a start.",
   "He starts helping the family in secret - paying bills, fixing their house, helping the younger child with school.",
   "The mother finds out. She is angry. She says: You think money can bring my son back? He says: No. Nothing can.",
   "He has a breakdown. He tries to end his own life. A stranger stops him and says: Living is your punishment. And your gift.",
   "The mother comes to his house. She is crying. She says: My son would not want you to die. He would want you to live better.",
   "She forgives him. Not because what he did was okay. Because forgiveness is the only way both of them can live.",
   "He starts a foundation in the victim's name - to help young drivers, to stop accidents, to save other families.",
   "Years later, the mother calls him son. He cries. He finally feels like a human being again.",
   "He will never forget that rainy night. But he learned: You cannot undo the past. You can only make the future better.",
   "One mistake does not have to be the end of your story. It can be the beginning of a better one.",
 ],
},
{
 "genre": "Deceit / Love And Lies",
 "tag": "Love / Deceit / Revenge / Marriage",
 "heroes": [("a wife who discovers her husband's secret", "Sarah"), ("a husband who discovers his wife's lie", "David"), ("a young nurse in London", "Sophie"), ("a detective in Paris", "Claire"), ("a singer in Nashville", "Rose")],
 "places": ["an apartment building in Brooklyn", "a beach house in Florida", "a church in the middle of nowhere", "a motel on a desert road", "a cottage in Ireland by the sea"],
 "second": ["THE OTHER WOMAN", "THE OTHER MAN", "THE BEST FRIEND", "THE LAWYER", "HER MOTHER"],
 "premise": "discovers their spouse has been living a double life for years",
 "detail": "Two phones. Two names. Two families. For 5 years, they thought they knew the person they married. They knew nothing.",
 "titles": ["My Husband Had A Second Family For 5 Years", "She Found Two Phones - Then Her World Collapsed", "The Wife He Loved And The Wife He Lied To"],
 "beats": [
   "Perfect marriage. Perfect house. Perfect photos on the wall. Everyone says: You two are goals. They believe it too.",
   "Small clues. A late call. A strange receipt. A perfume that is not hers. She tells herself: Don't be paranoid.",
   "She finds a second phone in his car. Her hands shake. She opens it. And her world stops.",
   "Messages. Photos. Another woman. Another life. For 5 years. While she was cooking dinner, he was living another life.",
   "She doesn't confront him immediately. She watches. She collects proof. She becomes a detective in her own house.",
   "The other woman is not a stranger. It is someone she knows. Someone she hugged at Christmas. Someone she trusted.",
   "She confronts him. He cries. He begs. He says: It meant nothing. She says: Then why did it last 5 years?",
   "Her best friend says: Leave him. Her mother says: Forgive him. She doesn't know who to listen to.",
   "He says he will end it. But she checks the phone again. He didn't end it. He just hid it better.",
   "She decides to leave. She packs her bags quietly. She writes a letter and leaves it on the table.",
   "He comes home to an empty house. He reads the letter. He falls to his knees. For the first time, he understands loss.",
   "She starts a new life alone. Small apartment. New job. She cries every night, but she is free.",
   "He tries to win her back. Flowers. Apologies. Therapy. She says: Love is not sorry. Love is not doing it in the first place.",
   "The other woman leaves him too. Now he is alone. He finally understands what he threw away.",
   "She meets someone new. A kind man. A honest man. He doesn't make her check phones. He makes her feel safe.",
   "Her ex-husband sees her happy with someone else. He is jealous. He says: That was supposed to be me.",
   "She forgives him, but she doesn't go back. She says: I forgive you for me, not for you. So I can move on.",
   "She learns: Sometimes the most painful truth is better than the most beautiful lie.",
   "She is not broken. She is stronger. She built a new life from the ashes of the old one.",
   "And in the end, she didn't lose a husband. She lost a liar. And she gained herself.",
 ],
},
{
 "genre": "Small Town Love Triangle",
 "tag": "Love / Jealousy / Choice / Drama",
 "heroes": [("a baker in a small French village", "Luc"), ("a waitress in a diner in Arizona", "Anna"), ("a fisherman in Norway", "Erik"), ("a librarian in Scotland", "Eleanor"), ("a farmer in Kansas", "John")],
 "places": ["a diner on Highway 66", "a bakery in Paris", "a tiny village in the Italian mountains", "a beach house in Florida", "a farmhouse with no neighbours"],
 "second": ["THE CHILDHOOD SWEETHEART", "THE NEW STRANGER IN TOWN", "THE BEST FRIEND", "HER MOTHER", "THE EX"],
 "premise": "is torn between the safe love they have known for years and a dangerous new love that just arrived in town",
 "detail": "One is safe. One is exciting. One has been there since childhood. One just walked into town yesterday. And the heart doesn't listen to logic.",
 "titles": ["She Had To Choose Between Two Men She Loved", "The Stranger Who Arrived And Ruined Everything", "Childhood Love vs New Love"],
 "beats": [
   "Small town. Everyone knows everyone. She has been with the same boy since high school. Safe. Comfortable. Boring?",
   "A stranger arrives in town. New. Mysterious. He walks into her diner/bakery and orders coffee. Their eyes meet.",
   "She tries to ignore it. She tells herself: I am happy. I am engaged. I am not that kind of girl.",
   "But the stranger keeps coming back. He is kind. He listens. He asks questions her fiance stopped asking years ago.",
   "Her childhood sweetheart notices she is distracted. He says: What's wrong? She says: Nothing. But her heart says: Everything.",
   "The stranger asks her to show him around town. She says yes. She shouldn't. But she does.",
   "They spend a day together - laughing, talking, walking by the river. She feels alive again. She feels guilty.",
   "Her fiance proposes again, more seriously this time. With a ring. In front of everyone. She freezes.",
   "She says yes, but her eyes look for the stranger in the crowd. He is there. And he looks heartbroken.",
   "The stranger decides to leave town. He says: I don't want to ruin your life. She says: You already did. You made me feel.",
   "She has a huge fight with her fiance. She says: You don't see me anymore. He says: I see you. I just don't know how to show it.",
   "Her best friend tells her the truth: You love them both. But in different ways. One is home. One is fire.",
   "She has to choose. Home or fire? Safe or alive? Past or future? She cries all night. She cannot decide.",
   "The stranger leaves. The bus leaves. She runs after it. She is barefoot, in the rain, screaming his name.",
   "She catches the bus. Or she doesn't. She stands in the road, breathing hard, and realises who she really wants.",
   "She goes back to her fiance and tells him the truth. He is hurt. But he says: Thank you for telling me. Not everyone would.",
   "They break up, but as friends. He says: I want you to be happy. Even if it's not with me. That is real love.",
   "She finds the stranger. She says: I chose you. Not because you are perfect. Because you make me feel like me.",
   "They start a new life together, in the same small town. People talk. People judge. But they don't care.",
   "In the end, she learned: The heart doesn't choose the easy love. It chooses the true love. Even if it is hard.",
 ],
},
]

HOOKS = [
    "Wait for the end, this will shock you.",
    "Stop scrolling - you need to hear this.",
    "Nobody believed this would happen.",
    "This story will make you cry. Watch till the end.",
    "Don't watch this alone at night.",
    "He thought he had lost everything. He was wrong.",
    "She thought she knew him. She didn't.",
]

def make_title(engine, hero_name):
    t = random.choice(engine["titles"])
    return t.replace("{hero}", hero_name)

def get_engine_for_series(series):
    if series.get("engine") and isinstance(series.get("engine"), dict) and "beats" in series["engine"]:
        return series["engine"]
    genre = series.get("genre", "")
    for e in STORY_ENGINES:
        if e["genre"] == genre:
            series["engine"] = e
            return e
    title = (series.get("title") or "").lower()
    if "love" in title or "marry" in title:
        pick = STORY_ENGINES[0]
    elif "friend" in title or "betray" in title:
        pick = STORY_ENGINES[1]
    elif "lost" in title or "millionaire" in title:
        pick = STORY_ENGINES[2]
    elif "brother" in title or "war" in title:
        pick = STORY_ENGINES[4]
    else:
        pick = random.choice(STORY_ENGINES)
    series["engine"] = pick
    series["genre"] = pick["genre"]
    if not series.get("hero"):
        series["hero"] = random.choice(pick["heroes"])
    if not series.get("place"):
        series["place"] = random.choice(pick["places"])
    return pick

def build_chapter(series, chapter_num):
    hero_desc, hero_name = series["hero"]
    hero_up = hero_name.upper()
    place = series["place"]
    engine = get_engine_for_series(series)
    title = series["title"]
    beats = engine["beats"]
    beat = beats[(chapter_num - 1) % len(beats)]
    second = random.choice(engine["second"])
    premise = engine["premise"]
    detail = engine["detail"]
    escalation = ""
    if chapter_num >= 20: escalation = " This is no longer just about him. Now, other lives are at stake too."
    if chapter_num >= 50: escalation = " He has come too far to turn back. If he stops now, everything he sacrificed will be for nothing."
    if chapter_num >= 80: escalation = " This is the final stretch. Every truth is about to come out at once."
    hook = random.choice(HOOKS)
    if chapter_num == 1:
        intro_line = f"{hook} Welcome to Sking Tales. {title} - Chapter 1."
        dialogue = f"""SCENE: {place}. {hero_up} is alone, thinking about his life.
{hero_up}: "I never thought my life would turn out like this. Not like this."
{second}: "You look like a person who has a lot on your mind. Can I sit?"
{hero_up}: "You can sit. But I warn you, my story is not a happy one."
{second}: "Good. I don't like happy stories. I like true ones. Tell me."
{hero_up}: "It started like this... I {premise}. {detail}"
{second}: "And what did you do? Did you fight? Did you run?"
{hero_up}: "I did what most people do. I pretended it wasn't happening. Until I couldn't anymore."
{second}: "Then what happened?"
{hero_up}: "That... is what I am about to tell you. And trust me, you won't believe it."
NARRATOR: {hero_name} took a deep breath. {beat}{escalation}
{hero_up}: "Wait... if I tell you the rest, you will look at me differently."
{second}: "Maybe. But I will still listen. Go on."
{hero_up}: "Okay. Tomorrow night. Same place. I will tell you everything."
{second}: "Promise me you will come. Don't disappear like the others."
{hero_up}: "I promise. This time, I will finish the story."
NARRATOR: And then... his phone rang. And everything changed again."""
    else:
        intro_line = f"Welcome back to Sking Tales. {title} - Chapter {chapter_num}. If you missed Chapter {chapter_num-1}, go watch it first."
        dialogue = f"""SCENE: Next night. Same place. {place}. {hero_up} is back, and he is not alone.
{hero_up}: "I came. Like I promised. Now, where did we stop?"
{second}: "You stopped at the hardest part. The part where everything fell apart."
{hero_up}: "Yeah. That part. Okay, listen. {beat}"
{second}: "Wait, are you serious? That really happened to you?"
{hero_up}: "I wish I was joking. I wish I could say I made it up. But I didn't. {detail}"
{second}: "So what did you do next? What would anyone do?"
{hero_up}: "I did the hardest thing. I didn't run. I stayed. I faced it."
{second}: "That takes courage. Most people would have run."
{hero_up}: "I wanted to run. Every day, I wanted to run. But something kept me here.{escalation}"
{second}: "What was it? Love? Fear? Revenge?"
{hero_up}: "All of it. And none of it. It was... I needed to know who I really was."
{second}: "And did you find out?"
{hero_up}: "Not yet. But tomorrow... tomorrow I will find out. And it will change everything."
{second}: "Then I will be here tomorrow. Same time. Don't keep me waiting."
NARRATOR: {hero_name} looked at the door. His hands were shaking. And then someone knocked from the other side."""
    script = f"""{intro_line}

{dialogue}

Follow Sking Tales NOW, because Chapter {chapter_num+1} comes tomorrow and you will not believe what happens next. Comment 'CHAPTER {chapter_num+1}' if you want it fast.
""".strip()
    yt_desc = f"""{title} - Chapter {chapter_num} | {engine["tag"]} | Sking Tales | ~90 sec

{hero_desc} in {place} {premise}.

Welcome to Sking Tales - Emotional, movie-style stories from America & Europe. New chapter every day. Characters talk, hearts break, truths come out.

Follow for Chapter {chapter_num+1} tomorrow.

#Shorts #SkingTales #StoryTime #EmotionalStory #AmericanTales #Viral #StoryTeller
"""
    tiktok_caption = f"""{title} - Chapter {chapter_num} 😱 | ~90 sec movie story

{hero_desc} in {place} {premise}.

Wait for Chapter {chapter_num+1} tomorrow... You won't believe the twist 👀

Follow @SkingTales for Chapter {chapter_num+1}

#SkingTales #StoryTime #EmotionalStory #AmericanTales #Viral #FYP #ForYou #StoryTeller #PlotTwist #SadStory
"""
    word_count = len(script.split())
    return {
        "niche": f"{engine['tag']} | Sking Tales",
        "title": f"{title} - Chapter {chapter_num} | Sking Tales",
        "original_title": title, "chapter": chapter_num,
        "hero": hero_desc, "place": place, "genre": engine["genre"],
        "idea": f"{hero_desc} in {place} {premise}.",
        "detail": detail, "beat": beat,
        "script": script, "part1": script,
        "word_count": word_count, "duration_estimate_sec": round(word_count / 150 * 60),
        "description": yt_desc,
        "hashtags": "#Shorts #SkingTales #StoryTime #EmotionalStory #AmericanTales #Viral",
        "tiktok_caption": tiktok_caption, "tiktok_title": f"{title} - Chapter {chapter_num} | Sking Tales",
        "thumbnail": f"THUMBNAIL TEXT (big yellow on black):\n\"{title.upper()[:28]}... CH {chapter_num}\"\n+ Dark town / lonely man / shocked face",
        "voiceover": f"VOICEOVER - Read slowly with emotion, act out the dialogue with 2 voices:\n\n{script}",
        "checklist": "1) Copy Script -> CapCut Text to Speech (use 2 voices for dialogue) 2) Add video + Captions 3) Export ONCE 4) Post to YouTube with YT Title 5) Post SAME video to TikTok with TikTok Caption"
    }

def new_series():
    engine = random.choice(STORY_ENGINES)
    h = random.choice(engine["heroes"]); p = random.choice(engine["places"])
    title = make_title(engine, h[1])
    series = {"title": title, "hero": h, "place": p, "engine": engine, "genre": engine["genre"], "current_chapter": 1, "chapters": [], "status": "active", "created_at": lagos_now().isoformat()}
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
<body><h1>🎬 Sking Tales Studio</h1><p class="muted">American / European Movie Tales | Endless Series | ~90 sec per chapter | YouTube Shorts + TikTok</p>
<div class="warn">✅ <b>How It Works:</b><br>1) <b>START NEW SERIES</b> = New hero, New Genre<br>2) <b>NEXT CHAPTER</b> = SAME hero, SAME story<br>3) <b>END SERIES</b> = Saves it in ALL SERIES, then you can start new one.<br>⚠️ DO NOT press START NEW SERIES while series is still going.</div>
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
const LS_KEY='sking_tales_saved_v3';
const LS_ALL_KEY='sking_tales_all_series_v3';
function getAllLocal(){ try{ return JSON.parse(localStorage.getItem(LS_ALL_KEY)||'[]'); }catch(e){ return []; } }
function saveToLocal(){ try{ localStorage.setItem(LS_KEY, JSON.stringify({series:CURRENT_SERIES, current:CURRENT, savedAt:new Date().toISOString()})); }catch(e){} }
function saveSeriesToAllList(series){ try{ let list=getAllLocal(); let idx=list.findIndex(s=>s.title===series.title); if(idx>=0) list[idx]=series; else list.push(series); localStorage.setItem(LS_ALL_KEY, JSON.stringify(list)); }catch(e){} }
function loadFromLocal(){ try{ let raw=localStorage.getItem(LS_KEY); if(!raw) return false; let d=JSON.parse(raw); if(!d || !d.series) return false; CURRENT_SERIES=d.series; CURRENT=d.current; return true; }catch(e){ return false; } }
function showTab(n){document.getElementById('view-home').style.display=n==='home'?'block':'none';document.getElementById('view-saved').style.display=n==='saved'?'block':'none';document.getElementById('tabHome').classList.toggle('active',n==='home');document.getElementById('tabSaved').classList.toggle('active',n==='saved');if(n==='saved')viewSaved();}
async function startSeries(){if(CURRENT_SERIES && CURRENT_SERIES.status==='active'){if(!confirm('You already have an ACTIVE series: '+CURRENT_SERIES.title+' - Chapter '+CURRENT_SERIES.current_chapter+'. Start a NEW one? This will end the old one.')) return;}document.getElementById('status').innerText='Starting new series...';let d=await (await fetch('/api/start-series',{method:'POST'})).json();CURRENT_SERIES=d.series;CURRENT={ideas:[d.chapter]};saveToLocal();saveSeriesToAllList(CURRENT_SERIES);render();document.getElementById('status').innerText='New Series Started! Chapter 1 ready. Saved in browser.';}
async function nextChapter(){if(!CURRENT_SERIES){alert('Start a series first!');return;}document.getElementById('status').innerText='Generating next chapter...';let res=await fetch('/api/next-chapter',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({title:CURRENT_SERIES.title})});let d=await res.json();if(!d.ok){alert('Error: '+(d.error||'No active series'));return;}CURRENT_SERIES=d.series;CURRENT={ideas:[d.chapter]};saveToLocal();saveSeriesToAllList(CURRENT_SERIES);render();document.getElementById('status').innerText='Chapter '+d.chapter.chapter+' ready! Saved!';}
async function endSeries(){if(!CURRENT_SERIES){alert('No active series');return;}if(!confirm('End this series at Chapter '+CURRENT_SERIES.current_chapter+'? You can still see it in ALL SERIES.')) return;try{await fetch('/api/end-series',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({title:CURRENT_SERIES.title})});}catch(e){} CURRENT_SERIES.status='ended'; saveToLocal(); saveSeriesToAllList(CURRENT_SERIES); document.getElementById('status').innerText='Series ENDED and SAVED in browser. Check ALL SERIES.'; render();}
async function sendDigest(){document.getElementById('status').innerText='Sending email...';let r=await (await fetch('/send-digest')).json();alert(r.result||'Sent!');document.getElementById('status').innerText=r.result||'Sent';}
function render(){if(!CURRENT) return;let s=CURRENT_SERIES;document.getElementById('seriesInfo').innerHTML='<span class="tag">'+s.status.toUpperCase()+' SERIES \\u2022 Chapter '+s.current_chapter+' / 100+ \\u2022 '+ (s.genre||'') +'</span><br><span class="big">'+s.title+'</span><br><span class="muted">'+s.hero[0]+' in '+s.place+'</span><br><span class="muted">Genre: '+ (s.genre||'') +'</span><br><span style="color:#00ff88">\\u2705 Saved in browser - safe on refresh</span>';let j=CURRENT.ideas[0];let h='<div class="card"><span class="tag">Chapter '+j.chapter+' \\u2022 ~'+(j.duration_estimate_sec||90)+' sec \\u2022 '+ (j.word_count||'') +' words \\u2022 YT + TikTok</span><br><b style="font-size:19px">'+j.title+'</b><br><span class="muted">'+j.idea+'</span><br><br><b>\\ud83c\\udfac MOVIE SCRIPT - Chapter '+j.chapter+' (Characters Talk):</b><textarea id="script-0">'+j.script+'</textarea><button class="green" onclick="copyText(\\'script-0\\')">\\ud83d\\udccb Copy Chapter Script For CapCut</button><b>\\u25b6\\ufe0f YOUTUBE:</b><textarea id="desc-0">'+j.description+'</textarea><button onclick="copyText(\\'desc-0\\')">\\ud83d\\udccb Copy YouTube Description</button><b>\\ud83c\\udfb5 TIKTOK CAPTION:</b><textarea id="tiktok-0" style="background:#000;border:2px solid #ff0050">'+j.tiktok_caption+'</textarea><button class="black" onclick="copyText(\\'tiktok-0\\')">\\ud83d\\udccb Copy TikTok Caption</button><b>#\\ufe0f\\u20e3 HASHTAGS:</b><textarea id="hash-0" style="height:60px">'+j.hashtags+'</textarea><button onclick="copyText(\\'hash-0\\')">\\ud83d\\udccb Copy Hashtags</button><b>\\ud83d\\uddbc\\ufe0f THUMBNAIL:</b><textarea id="thumb-0" style="height:80px">'+j.thumbnail+'</textarea><button class="orange" onclick="copyText(\\'thumb-0\\')">\\ud83d\\udccb Copy Thumbnail</button></div>';document.getElementById('out').innerHTML=h;}
async function copyText(id){let ta=document.getElementById(id);try{ await navigator.clipboard.writeText(ta.value); alert('Copied! Paste into CapCut / YouTube / TikTok. Your story is still saved.'); }catch(e){ ta.select(); document.execCommand('copy'); alert('Copied!'); }}
async function load(){
  if(loadFromLocal() && CURRENT_SERIES){
    render(); document.getElementById('status').innerText='Restored from saved: '+CURRENT_SERIES.title+' - Chapter '+CURRENT_SERIES.current_chapter;
    try{ let d=await (await fetch('/api/series')).json(); document.getElementById('savedCount').innerText=Math.max((d.series||[]).length, getAllLocal().length); }catch(e){ document.getElementById('savedCount').innerText=getAllLocal().length; }
    return;
  }
  let d=await (await fetch('/api/series')).json();let list=d.series||[];let active=list.filter(x=>x.status==='active');document.getElementById('savedCount').innerText=Math.max(list.length, getAllLocal().length);if(active.length){CURRENT_SERIES=active[active.length-1];let last=CURRENT_SERIES.chapters[CURRENT_SERIES.chapters.length-1];CURRENT={ideas:[last]};saveToLocal();saveSeriesToAllList(CURRENT_SERIES);render();document.getElementById('status').innerText='Resumed: '+CURRENT_SERIES.title+' - Chapter '+CURRENT_SERIES.current_chapter;}
}
async function viewSaved(){
  let serverList=[]; try{ let d=await (await fetch('/api/series')).json(); serverList=d.series||[]; }catch(e){}
  let localList=getAllLocal();
  let merged={}; serverList.forEach(s=>merged[s.title]=s); localList.forEach(s=>merged[s.title]=s);
  let list=Object.values(merged);
  if(!list.length){document.getElementById('savedOut').innerHTML='<p>No series yet. Your current series is saved in this browser.</p>';return;}
  let h='';list.forEach((s,i)=>{h+='<div class="card"><b>'+s.title+'</b> — '+s.status+' \\u2022 '+s.chapters.length+' chapters<br><span class="muted">'+s.hero[0]+' in '+s.place+'</span><br>';s.chapters.forEach((c)=>{h+='<textarea style="height:140px">CH '+c.chapter+': '+c.script+'</textarea>';});h+='</div>';});document.getElementById('savedOut').innerHTML=h;
}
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
    if not target:
        if title:
            engine = random.choice(STORY_ENGINES)
            h = random.choice(engine["heroes"]); p = random.choice(engine["places"])
            target = {"title": title, "hero": h, "place": p, "engine": engine, "genre": engine["genre"], "current_chapter": 1, "chapters": [], "status": "active", "created_at": lagos_now().isoformat()}
            all_series.append(target)
        else:
            return jsonify({"ok": False, "error": "No active series. Start a new series first."})
    nxt = target["current_chapter"] + 1
    if nxt > 200: return jsonify({"ok": False, "error": "Series reached 200 chapters. End it and start a new one!"})
    target["current_chapter"] = nxt
    try:
        ch = build_chapter(target, nxt)
    except Exception as e:
        return jsonify({"ok": False, "error": f"Build failed: {str(e)}"})
    target["chapters"].append(ch)
    save_all_series(all_series)
    return jsonify({"ok": True, "series": target, "chapter": ch})
@app.route("/api/end-series", methods=["POST"])
def api_end():
    data = request.get_json(force=True, silent=True) or {}
    title = data.get("title")
    all_series = load_series()
    found = False
    for s in reversed(all_series):
        if (not title or s["title"]==title) and s.get("status")=="active":
            s["status"]="ended"; found=True; break
    save_all_series(all_series)
    return jsonify({"ok": True, "found_on_server": found})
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
