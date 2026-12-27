import tkinter as tk
from tkinter import scrolledtext
import random
import re

# Core conversation logic and short-term memory.
class MindBot:
    # Initialize conversation state and topic-specific response rules.
    def __init__(self):
        self.last_topic = None
        self.waiting_for = False
        self.awaiting_choice = False
        self.pending_topic = None
        self.pending_message = ""
        self.last_question = None
        self.question_history = []
        self.topic_memory = {}
        # Define topic keywords, opening prompts, and follow-up patterns.
        self.topics = {
            "university": ("دانشگاه", ["دانشگاه", "درس", "امتحان", "استاد", "کلاس", "پروژه", "تکلیف"],
                "این روزها بیشتر درگیر کدام بخش دانشگاه هستی؟",
                [(r"امتحان|درس|نمره|مطالعه|خواندن", "کدام درس یا امتحان بیشتر ذهنت را مشغول کرده؟"),
                 (r"پروژه|تکلیف|تمرین", "موضوع پروژه یا تکلیفت چیست و کدام بخشش دشوارتر است؟"),
                 (r"استاد|کلاس|همکلاس", "چه اتفاقی در کلاس یا ارتباط با استاد افتاده؟"),
                 (r"وقت|زمان|برنامه|زیاد|فشار", "بیشتر کمبود وقت اذیتت می‌کند یا حجم کارها؟")],
                "در این شرایط کدام بخش برایت سخت‌تر یا مهم‌تر است؟"),
            "feeling": ("احساسات", ["خسته", "ناراحت", "خوشحال", "عصبی", "نگران", "استرس", "غمگین", "بی‌حوصله"],
                "چه چیزی باعث شده چنین احساسی داشته باشی؟",
                [(r"امتحان|درس|دانشگاه|پروژه", "فشار درس‌ها بیشتر باعث این حس شده یا نگرانی درباره نتیجه آن‌ها؟"),
                 (r"خانواده|مادر|پدر|خواهر|برادر", "رفتار کدام‌یک از اعضای خانواده بیشتر روی حالت اثر گذاشته؟"),
                 (r"دوست|رفیق|تنها|رابطه", "این اتفاق در رابطه‌ات با دوستانت چه تأثیری گذاشته؟"),
                 (r"کار|مشغله|وقت|زمان", "کدام مسئولیت یا مشغله بیشتر خسته‌ات کرده؟")],
                "فکر می‌کنی چه چیزی بیشتر از همه در ایجاد این حس نقش داشته؟"),
            "family": ("خانواده", ["خانواده", "مادر", "مامان", "پدر", "بابا", "خواهر", "برادر", "فامیل"],
                "دوست داری درباره چه موضوعی در خانواده‌ات صحبت کنیم؟",
                [(r"بحث|دعوا|اختلاف|ناراحت", "معمولاً اختلاف‌نظرهایتان چطور پیش می‌رود؟"),
                 (r"حمایت|کمک|درک|توجه", "دوست داشتی در آن موقعیت چه نوع حمایتی از تو می‌شد؟"),
                 (r"مادر|مامان|پدر|بابا|خواهر|برادر", "رفتار آن شخص چه تأثیری روی تو گذاشته؟")],
                "دوست داری در این رابطه چه چیزی بهتر یا متفاوت شود؟"),
            "friends": ("دوستی", ["دوستم", "دوستام", "رفیق", "همکلاسی", "هم‌کلاسی", "تنهایی", "دوستی"],
                "این روزها رابطه‌ات با دوستانت چطور است؟",
                [(r"تنها|دعوت|جمع|گروه|بیرون", "در چه موقعیت‌هایی بیشتر احساس تنهایی یا کنار گذاشته شدن می‌کنی؟"),
                 (r"اختلاف|بحث|ناراحت|دلخور", "فکر می‌کنی دلیل اصلی این دلخوری چه بوده؟"),
                 (r"صمیمی|اعتماد|حمایت", "چه چیزی باعث می‌شود به یک دوست احساس نزدیکی و اعتماد کنی؟")],
                "به نظرت چه چیزی می‌تواند این رابطه را بهتر کند؟"),
            "hobby": ("علاقه‌مندی‌ها", ["موسیقی", "آهنگ", "فیلم", "سریال", "کتاب", "ورزش", "بازی", "سرگرمی"],
                "در اوقات فراغت بیشتر از چه فعالیتی لذت می‌بری؟",
                [(r"موسیقی|آهنگ|خواننده", "بیشتر چه سبک موسیقی یا چه خواننده‌ای را دوست داری؟"),
                 (r"فیلم|سریال|بازیگر", "چه ژانر یا نوع داستانی را بیشتر می‌پسندی؟"),
                 (r"کتاب|مطالعه|رمان", "معمولاً چه موضوع یا ژانری را برای خواندن انتخاب می‌کنی؟"),
                 (r"ورزش|تمرین|باشگاه", "چه چیزی در این ورزش برایت جذاب‌تر است؟")],
                "چه چیزی در این سرگرمی برایت از همه جذاب‌تر است؟"),
            "art": ("هنر", ["هنر", "نقاشی", "طراحی", "عکاسی", "مجسمه", "خطاطی", "گرافیک"],
                "بیشتر به کدام شاخه هنر علاقه داری؟",
                [(r"نقاشی|طراحی|رنگ|مداد", "بیشتر چه سبک یا موضوعی را دوست داری طراحی کنی؟"),
                 (r"عکاسی|عکس|دوربین", "بیشتر از عکاسی چه چیزهایی می‌گیری؛ طبیعت، آدم‌ها یا سوژه‌های دیگر؟"),
                 (r"گرافیک|دیجیتال|کامپیوتر", "به طراحی دیجیتال علاقه داری یا کارهای دستی را ترجیح می‌دهی؟"),
                 (r"یادگرفتن|آموزش|شروع|تجربه", "تا حالا خودت این هنر را تجربه کرده‌ای یا دوست داری از آن شروع کنی؟")],
                "چه چیزی در این شاخه هنری برایت جذاب است؟"),
            "travel": ("سفر", ["سفر", "مسافرت", "گردش", "طبیعت‌گردی", "مقصد"],
                "بیشتر دوست داری به چه نوع جاهایی سفر کنی؟",
                [(r"دریا|ساحل", "در سفر ساحلی بیشتر از آرامش دریا لذت می‌بری یا فعالیت‌های کنار ساحل؟"),
                 (r"کوه|جنگل|طبیعت", "ترجیح می‌دهی در طبیعت استراحت کنی یا پیاده‌روی و گشت‌وگذار داشته باشی؟"),
                 (r"شهر|تاریخی|موزه|معماری", "در شهرهای جدید بیشتر به دیدن مکان‌های تاریخی علاقه داری یا شناخت زندگی مردم؟"),
                 (r"خارج|کشور", "کدام کشور یا مقصد خارجی بیشتر از همه برایت جذاب است؟"),
                 (r"دوست|خانواده|تنهایی|همراه", "معمولاً ترجیح می‌دهی با چه کسانی سفر کنی؟")],
                "در یک سفر خوب، کدام بخش برایت از همه مهم‌تر است؟"),
            "bot": ("خودم", ["تو کی", "اسمت", "ربات", "هوش مصنوعی", "واقعی هستی"],
                "من MindBot هستم و با الگوها و قوانین ساده پاسخ می‌دهم. به نظرت چه چیزی یک گفت‌وگو را طبیعی می‌کند؟",
                [], "به نظرت برای طبیعی‌تر شدن گفت‌وگو چه چیزی کم دارم؟")
        }
        self.positive = ["خوب", "عالی", "خوشحال", "لذت", "جذاب", "دوست دارم", "موفق"]
        self.negative = ["بد", "سخت", "ناراحت", "غمگین", "خسته", "نگران", "استرس", "اذیت"]
        self.reaction_replies = {
            "negative": ["به نظر می‌رسد این موضوع کمی تحت فشارت گذاشته.", "می‌فهمم که این وضعیت می‌تواند خسته‌کننده باشد.", "پس این موضوع چندان برایت راحت نبوده."],
            "positive": ["چه خوب که از این موضوع لذت می‌بری.", "به نظر می‌رسد این موضوع برایت هیجان‌انگیز است.", "خوشحالم که تجربه مثبتی برایت بوده."],
            "neutral": ["متوجه شدم.", "دارم بهتر متوجه منظورت می‌شوم.", "ممنون که بیشتر توضیح دادی."]
        }
        self.extra_questions = {
            "university": ["الان بیشتر به برنامه‌ریزی نیاز داری یا کمک در خود درس‌ها؟", "از بین کارهایت، کدام را دوست داری زودتر به سرانجام برسانی؟"],
            "feeling": ["این فشار بیشتر روی آرامشت اثر گذاشته یا تمرکزت؟", "وقتی به این موضوع فکر می‌کنی، کدام بخش بیشتر نگرانت می‌کند؟"],
            "family": ["دوست داری در چنین موقعیتی چه واکنشی از طرف آن‌ها ببینی؟", "تا حالا توانسته‌ای درباره احساست با آن‌ها صحبت کنی؟"],
            "friends": ["دوست داری رابطه‌ات با دوستانت در ادامه چطور باشد؟", "تا حالا برای بهتر شدن این وضعیت اقدامی کرده‌ای؟"],
            "hobby": ["دوست داری این علاقه را جدی‌تر دنبال کنی؟", "چه چیزی باعث شد به این سرگرمی علاقه‌مند شوی؟"],
            "art": ["دوست داری در این زمینه چه مهارتی را بیشتر یاد بگیری؟", "معمولاً از چه چیزی برای ایده گرفتن استفاده می‌کنی؟"],
            "travel": ["اگر همین امسال فرصت سفر داشته باشی، کجا را انتخاب می‌کنی؟", "در سفر ترجیح می‌دهی برنامه‌ریزی دقیق داشته باشی یا آزادانه بگردی؟"],
            "bot": ["به نظرت کدام بخش پاسخ‌هایم طبیعی‌تر یا غیرطبیعی‌تر است؟", "چه نوع سؤالی باعث می‌شود گفت‌وگو برایت جذاب‌تر شود؟"]
        }

    # Normalize Persian text before matching keywords.
    def normalize(self, text):
        text = text.strip().replace("ي", "ی").replace("ك", "ک").replace("ۀ", "ه")
        return re.sub(r"\s+", " ", text.lower())

    # Detect the most relevant topic in the user's message.
    def find_topic(self, text):
        matches = [(len(key), topic) for topic, data in self.topics.items()
                   for key in data[1] if key in text]
        return max(matches)[1] if matches else None

    # Check whether the user explicitly requests a topic change.    
    def is_topic_change(self, text):
        pattern = (
            r"موضوع.{0,8}(عوض|جدید|تغییر)|"
            r"بریم سراغ|"
            r"حالا درباره|"
            r"می.?خواهم درباره|می.?خواهم در مورد|"
            r"می.?خوام درباره|می.?خوام در مورد"
        )
        return bool(re.search(pattern, text))

    # Recognize short affirmative and negative responses.    
    def is_yes(self, text):
        return bool(re.fullmatch(r"(آره|اره|بله|حتما|حتماً|درسته|دقیقاً|دقیقا|باشه)", text))    
    def is_no(self, text):
        return bool(re.fullmatch(r"(نه|خیر|نخیر|نه ممنون|فعلا نه|فعلاً نه)", text))

    # Choose a response based on emotional keywords.    
    def reaction(self, text):
        if any(word in text for word in self.negative):
            kind = "negative"
        elif any(word in text for word in self.positive):
            kind = "positive"
        else:
            kind = "neutral"
        return random.choice(self.reaction_replies[kind])

    # Keep a short history for each conversation topic.    
    def remember(self, topic, text):
        history = self.topic_memory.setdefault(topic, [])
        history.append(text)
        self.topic_memory[topic] = history[-5:]

    # Reflect simple statements to make replies feel more personal.
    def reflect(self, text):
        patterns = [(r"من به (.+?) علاقه دارم", r"پس به \1 علاقه داری"),
                    (r"من دوست دارم (.+)", r"پس دوست داری \1"),
                    (r"من از (.+?) خوشم میاد", r"پس از \1 خوشت می‌آید")]
        for pattern, replacement in patterns:
            if re.search(pattern, text):
                return re.sub(pattern, replacement, text)
        return None

    # Select a follow-up question using recent conversation context.
    def next_question(self, topic, answer):
        data = self.topics[topic]
        context = " ".join(self.topic_memory.get(topic, [])[-4:])
        combined = context + " " + answer
        candidates = [q for pattern, q in data[3] if re.search(pattern, answer)]
        if topic == "feeling" and re.search(r"امتحان|درس|پروژه|زیاد|فشار", answer): candidates.insert(0, "از بین امتحان‌ها و پروژه‌ها، کدام مورد بیشتر نگرانت کرده؟")
        if topic == "university":
            if re.search(r"پروژه|تکلیف|تمرین", answer):
                candidates.insert(0, "در پروژه یا تکلیفت دقیقاً کدام بخش بیشتر وقتت را می‌گیرد؟")
            elif re.search(r"زیاد|حجم|فشار|همه|چندتا", answer):
                candidates.insert(0, "با توجه به حجم کارها، کدام امتحان یا پروژه فوری‌تر است؟")
            elif re.search(r"امتحان|درس|نمره", answer):
                candidates.insert(0, "کدام امتحان یا درس از همه بیشتر نگرانت کرده؟")
            elif re.search(r"امتحان|درس|پروژه", combined):
                candidates.insert(0, "از چیزهایی که گفتی، کدام مورد الان اولویت بیشتری دارد؟")
        candidates += [data[4]] + self.extra_questions.get(topic, [])
        for question in candidates:
            if question not in self.question_history[-3:]:
                self.last_question = question
                self.question_history.append(question)
                return question
        self.last_question = "می‌توانی یک مثال یا جزئیات تازه درباره‌اش بگویی؟"
        self.question_history.append(self.last_question)
        return self.last_question

    # Start a topic and reset its conversation history.    
    def start_topic(self, topic, message):
        self.last_topic, self.waiting_for = topic, True
        self.last_question = self.topics[topic][2]
        self.question_history = [self.last_question]
        self.topic_memory[topic] = []
        self.remember(topic, message)
        return self.last_question

    # Ask before switching away from the current topic.    
    def begin_topic_change(self, topic, message):
        old_name = self.topics[self.last_topic][0]
        self.pending_topic, self.pending_message = topic, message
        self.awaiting_choice, self.waiting_for = True, False
        return (f"تا اینجا درباره {old_name} صحبت می‌کردیم. دوست داری همان بحث را "
                f"ادامه بدهیم یا درباره {self.topics[topic][0]} صحبت کنیم؟")

    # Process the user's choice to continue or switch topics.
    def handle_choice(self, text):
        if any(word in text for word in ["جدید", "عوض", "تغییر", "بریم"]):
            topic, message = self.pending_topic, self.pending_message
            self.awaiting_choice = False
            self.pending_topic, self.pending_message = None, ""
            return self.start_topic(topic, message)
        if any(word in text for word in ["ادامه", "قبلی", "همین"]):
            self.awaiting_choice = False
            self.pending_topic, self.pending_message = None, ""
            self.waiting_for = True
            return "حتماً، پس همان موضوع را ادامه بدهیم. کدام بخشش برایت مهم‌تر است؟"
        return "منظورت ادامه موضوع قبلی است یا شروع موضوع جدید؟"

    # Main rule-based response flow.    
    def reply(self, user_text):
        text = self.normalize(user_text)
        if not text:
            return "پیامت خالی است؛ چیزی بنویس تا گفت‌وگو را ادامه بدهیم."
        if re.fullmatch(r"(سلام|درود|hello|hi)[!،,. ]*", text):
            return "سلام! خوش اومدی. دوست داری درباره چه چیزی صحبت کنیم؟"
        if any(word in text for word in ["خداحافظ", "فعلا", "فعلاً", "بای", "خدانگهدار"]):
            self.last_topic = self.pending_topic = None
            self.last_question = None
            self.question_history = []
            self.topic_memory = {}
            self.waiting_for = self.awaiting_choice = False
            self.pending_message = ""
            return "از صحبت‌کردن باهات خوشحال شدم. تا گفت‌وگوی بعدی!"
        if any(word in text for word in ["ممنون", "مرسی", "متشکرم"]):
            return "خواهش می‌کنم! دوست داری گفت‌وگو را ادامه بدهیم؟"
        detected = self.find_topic(text)
        if self.awaiting_choice:
            return self.handle_choice(text)
        if self.last_topic and detected and detected != self.last_topic and self.is_topic_change(text):
            return self.begin_topic_change(detected, text)
        
        if self.waiting_for and self.last_topic:
            self.remember(self.last_topic, text)
            if self.is_no(text):
                return "اشکالی ندارد. دوست داری از کدام بخش همین موضوع صحبت کنیم؟"
            if self.is_yes(text):
             return self.topics[self.last_topic][4]
            reaction, reflection = self.reaction(text), self.reflect(text)
            question = self.next_question(self.last_topic, text)
            return f"{reflection or reaction} {question}"
        
        if detected:
            return self.start_topic(detected, text)
        if self.last_topic:
            self.remember(self.last_topic, text)
            if self.is_no(text):
                return "اشکالی ندارد. دوست داری از کدام بخش همین موضوع صحبت کنیم؟"
            if self.is_yes(text):
                return self.topics[self.last_topic][4]
            return f"{self.reaction(text)} {self.next_question(self.last_topic, text)}"
        if "نمی‌دونم" in text or "نمی‌دانم" in text:
            return "اشکالی ندارد؛ می‌توانیم با یک موضوع ساده شروع کنیم. به چه چیزی علاقه داری؟"
        return random.choice(["می‌توانی کمی بیشتر توضیح بدهی؟",
                              "چه چیزی در این موضوع برایت مهم‌تر است؟",
                              "می‌توانی یک مثال بزنی تا بهتر متوجه منظورت شوم؟"])

# Tkinter interface for chatting with MindBot.
class MindBotApp:
    def __init__(self, root):
        self.bot, self.root = MindBot(), root
        root.title("MindBot | گفت‌وگو")
        root.geometry("650x570")
        root.minsize(480, 420)
        root.configure(bg="#f2f4f7")
        tk.Label(root, text="MindBot", font=("Segoe UI", 18, "bold"),
                 bg="#f2f4f7", fg="#243447").pack(pady=(12, 2))
        tk.Label(root, text="یک گفت‌وگوی ساده و قانون‌محور",
                 font=("Segoe UI", 10), bg="#f2f4f7", fg="#667085").pack(pady=(0, 10))
        self.chat_area = scrolledtext.ScrolledText(root, wrap=tk.WORD, font=("Segoe UI", 11),
            bg="white", fg="#202124", padx=12, pady=10, state=tk.DISABLED)
        self.chat_area.pack(fill=tk.BOTH, expand=True, padx=14, pady=6)
        self.chat_area.tag_configure("user", justify="right", foreground="#145da0")
        self.chat_area.tag_configure("bot", justify="right", foreground="#263238")
        frame = tk.Frame(root, bg="#f2f4f7")
        frame.pack(fill=tk.X, padx=14, pady=(8, 14))
        self.entry = tk.Entry(frame, font=("Segoe UI", 12), justify="right", relief=tk.SOLID, bd=1)
        self.entry.pack(side=tk.RIGHT, fill=tk.X, expand=True, ipady=9)
        self.entry.bind("<Return>", self.send_message)
        tk.Button(frame, text="ارسال", font=("Segoe UI", 10, "bold"), command=self.send_message,
            bg="#315c8c", fg="white", activebackground="#24466d",
            activeforeground="white", relief=tk.FLAT, padx=18, pady=8).pack(side=tk.LEFT, padx=(0, 8))
        self.add_message("MindBot", "سلام! خوش اومدی. دوست داری درباره چه چیزی صحبت کنیم؟", "bot")
        self.entry.focus_set()

    # Display a message in the chat window.
    def add_message(self, speaker, message, tag):
        self.chat_area.configure(state=tk.NORMAL)
        self.chat_area.insert(tk.END, f"{speaker}:\n{message}\n\n", tag)
        self.chat_area.configure(state=tk.DISABLED)
        self.chat_area.see(tk.END)

    # Read input, generate a reply, and display it.
    def send_message(self, event=None):
        message = self.entry.get().strip()
        if not message:
            return
        self.entry.delete(0, tk.END)
        self.add_message("شما", message, "user")
        answer = self.bot.reply(message)
        self.root.after(300, lambda: self.add_message("MindBot", answer, "bot"))

# Create and run the application.
if __name__ == "__main__":
    window = tk.Tk()
    app = MindBotApp(window)
    window.mainloop()
