from flask import Flask, render_template, jsonify, request, session, redirect, url_for
import json
from datetime import datetime

app = Flask(__name__)
app.secret_key = "cognitive_biases_secret_key_2024"

# ── Data ──────────────────────────────────────────────────────────────────────
BIASES = [
    {
        "id": 1,
        "slug": "confirmation-bias",
        "name": "Confirmation Bias",
        "color": "#4ECDC4",
        "icon": "🔍",
        "tagline": "We seek what confirms us.",
        "see_it": {
            "headline": "Look at this search results page. Something subtle is happening.",
            "scenario": "A user searches 'Is coffee bad for you?' on a health app. The results show:",
            "bullets": [
                "☕ 'Coffee Linked to Heart Problems — New Study'",
                "☕ '5 Reasons Coffee Is Destroying Your Health'",
                "☕ 'Doctors Warn: Cut Your Coffee Intake Now'",
                "✅ 'Coffee May Reduce Alzheimer's Risk' (buried on page 3)",
                "✅ 'Study: Moderate Coffee Drinkers Live Longer' (not shown)"
            ],
            "prompt": "Why does the app only surface negative coffee articles when thousands of positive studies also exist?"
        },
        "name_it": {
            "reveal": "The algorithm learned what the user believes — and fed it back to them.",
            "definition": "Confirmation bias is the tendency to search for, interpret, and recall information in a way that confirms our pre-existing beliefs.",
            "what_happens": "Users who believe coffee is bad will click negative articles → the algorithm learns this preference → surfaces more negative articles → belief strengthens.",
            "ux_consequence": "Search algorithms, recommendation engines, and social feeds can trap users in echo chambers — reinforcing beliefs rather than informing them.",
            "rule": "RULE: Ask — 'Is this interface showing users what they need to know, or what they already believe?'"
        },
        "practice": {
            "scenario": "A news aggregator app shows a user only articles that match their past reading habits. After 3 months, the user believes a fringe economic theory is mainstream.",
            "question": "Which UX pattern caused this?",
            "options": ["A. The app's font was too small to read opposing views", "B. Personalization without exposure to diverse perspectives", "C. The user didn't have push notifications enabled", "D. The app's color scheme was misleading"],
            "answer": 1,
            "explanation": "Personalization algorithms optimizing for engagement can create filter bubbles — a direct consequence of confirmation bias baked into UX design."
        }
    },
    {
        "id": 2,
        "slug": "false-consensus-bias",
        "name": "False Consensus Bias",
        "color": "#F7B731",
        "icon": "👥",
        "tagline": "We assume others think like us.",
        "see_it": {
            "headline": "A designer creates an onboarding flow. Spot what they assumed.",
            "scenario": "A senior UX designer at a tech company builds an app onboarding with:",
            "bullets": [
                "⚡ No tutorial — 'Everyone knows how to swipe'",
                "⚡ Skipped permission explanations — 'Obviously we need location access'",
                "⚡ Dense settings menu on screen 1 — 'Power users will love this'",
                "⚡ No help button — 'Who reads help docs anyway?'",
                "⚡ Keyboard shortcuts prominently displayed — 'This is how I use apps'"
            ],
            "prompt": "The app has a 70% drop-off rate in the first minute. What assumption did the designer make?"
        },
        "name_it": {
            "reveal": "The designer assumed their own mental model was everyone's mental model.",
            "definition": "False consensus bias is the tendency to overestimate how much other people share our own beliefs, behaviors, and preferences.",
            "what_happens": "Designers build for themselves → assume all users have the same technical fluency → skip onboarding that 'everyone already knows' → new users feel lost and abandon.",
            "ux_consequence": "Features that feel 'obvious' to the design team may be completely opaque to real users. This leads to poor onboarding, confusing navigation, and high abandonment rates.",
            "rule": "RULE: Ask — 'Am I designing for myself, or for the full range of people who will actually use this?'"
        },
        "practice": {
            "scenario": "A developer builds a form with no field labels — just placeholder text — because 'everyone knows what an email field looks like.' Users over 60 have a 90% error rate.",
            "question": "What assumption caused this UX failure?",
            "options": ["A. The form was too short", "B. The color contrast was too low", "C. The developer assumed all users share their own familiarity with web conventions", "D. The submit button was in the wrong place"],
            "answer": 2,
            "explanation": "False consensus bias led the developer to assume universal familiarity. When placeholder text disappears on focus, users with lower digital literacy lose context entirely."
        }
    },
    {
        "id": 3,
        "slug": "primacy-bias",
        "name": "Primacy Bias",
        "color": "#A29BFE",
        "icon": "1️⃣",
        "tagline": "First impressions reshape everything after.",
        "see_it": {
            "headline": "Two identical apps. One has a polished splash screen. Which gets better reviews?",
            "scenario": "An A/B test of a budgeting app:",
            "bullets": [
                "🅐 Version A: Loads instantly to a cluttered dashboard",
                "🅐 Version A: Functional, accurate, fast — but users rate it 3.1★",
                "🅑 Version B: 2-second animated logo + tagline on launch",
                "🅑 Version B: Identical functionality — users rate it 4.4★",
                "📊 Same features. Same data. Same performance. Different first moment."
            ],
            "prompt": "Why do users consistently rate Version B higher despite identical functionality?"
        },
        "name_it": {
            "reveal": "The first thing users experience colors how they perceive everything that follows.",
            "definition": "Primacy bias is the cognitive tendency to give disproportionate weight to the first information we receive — in UX, the first screen, interaction, or impression.",
            "what_happens": "A polished onboarding experience primes users to trust the product → they interpret minor issues charitably → they rate the app higher overall.",
            "ux_consequence": "The first screen, first interaction, and first 10 seconds are disproportionately important. A bad first impression is nearly impossible to recover from, while a great one forgives later flaws.",
            "rule": "RULE: Ask — 'What is the very first thing a user experiences, and does it set the right tone?'"
        },
        "practice": {
            "scenario": "A job application platform shows a salary range field as the very first input. Later research shows users find the app 'greedy' even though the field is standard.",
            "question": "How does primacy bias explain this perception?",
            "options": ["A. Salary fields are technically difficult to implement correctly", "B. The first input framed the entire experience as being about money, coloring all subsequent perceptions", "C. Users prefer short forms", "D. The field was in the wrong color"],
            "answer": 1,
            "explanation": "Primacy bias means the salary field — appearing first — primed users to interpret the whole product through a financial/transactional lens, even when later fields were neutral."
        }
    },
    {
        "id": 4,
        "slug": "recency-bias",
        "name": "Recency Bias",
        "color": "#FD7272",
        "icon": "⏱️",
        "tagline": "The last thing sticks.",
        "see_it": {
            "headline": "A user completes a 20-step checkout. The last screen crashes. What do they remember?",
            "scenario": "E-commerce checkout experience:",
            "bullets": [
                "✅ Steps 1–19: Fast, clear, well-designed",
                "✅ Beautiful product images, transparent pricing",
                "✅ Easy address autofill, saved payment methods",
                "💥 Step 20: Error page — 'Something went wrong'",
                "📧 No confirmation email. User isn't sure if order went through."
            ],
            "prompt": "The user leaves a 1-star review: 'Terrible experience.' Is that an accurate reflection of the 20-step journey?"
        },
        "name_it": {
            "reveal": "The final experience dominates the user's memory — even when 95% was excellent.",
            "definition": "Recency bias is the tendency to weight recent events more heavily than earlier ones when forming judgments or memories.",
            "what_happens": "A crashed final step overwrites the memory of 19 smooth steps → user's overall impression = the crash → negative review.",
            "ux_consequence": "The end of a user journey — checkout confirmation, export success, final onboarding screen — is disproportionately powerful. A great ending forgives friction earlier; a bad ending ruins everything before it.",
            "rule": "RULE: Ask — 'What is the LAST thing users experience, and does it leave them feeling good?'"
        },
        "practice": {
            "scenario": "A meditation app has a beautiful 10-minute session. At the end, it shows a disruptive full-screen upsell ad for premium before the user can see their session stats.",
            "question": "How does recency bias affect user satisfaction?",
            "options": ["A. Users enjoy the upsell because they're relaxed", "B. The 10 minutes of calm are irrelevant to the overall experience", "C. The jarring final screen overwrites the positive session memory, leading to lower satisfaction ratings", "D. Users rate the app based on the middle of the session"],
            "answer": 2,
            "explanation": "Recency bias means the last thing users see — an aggressive upsell interrupting a calm moment — disproportionately defines how they remember and rate the entire session."
        }
    },
    {
        "id": 5,
        "slug": "implicit-bias",
        "name": "Implicit Bias",
        "color": "#55EFC4",
        "icon": "🧠",
        "tagline": "What we don't see, we still encode.",
        "see_it": {
            "headline": "A hiring platform's AI ranks candidates. Spot the pattern.",
            "scenario": "An AI-powered resume screener trained on 10 years of company hiring data:",
            "bullets": [
                "👤 Candidate A (male name, golf hobby): Score 87/100 — 'Strong fit'",
                "👤 Candidate B (female name, identical resume): Score 61/100 — 'Possible fit'",
                "👤 Candidate C (traditionally Black name): Score 54/100 — 'Weak fit'",
                "👤 Candidate D (shortened to 'J. Smith'): Score 85/100 — 'Strong fit'",
                "📊 Same qualifications. Dramatically different scores."
            ],
            "prompt": "The algorithm was never told about race or gender. How are these biases appearing in the output?"
        },
        "name_it": {
            "reveal": "The AI learned from biased historical hiring decisions — and encoded those biases at scale.",
            "definition": "Implicit bias refers to unconscious attitudes or stereotypes that affect decisions without the decision-maker's awareness. In UX/AI, systems trained on biased data reproduce and amplify those biases.",
            "what_happens": "Historically, certain groups were hired less → AI trained on this data learns the 'pattern' → deprioritizes similar candidates → discrimination is automated and scaled.",
            "ux_consequence": "From facial recognition that performs poorly on darker skin tones, to voice assistants that misunderstand accents, to forms that only accept certain name formats — design decisions embed bias invisibly.",
            "rule": "RULE: Ask — 'Who did we NOT design for? What assumptions about users are embedded in this system?'"
        },
        "practice": {
            "scenario": "A healthcare app's symptom checker was trained primarily on data from white male patients. Female users and users of color consistently receive less accurate diagnoses.",
            "question": "What type of bias is embedded in this system?",
            "options": ["A. Recency bias from using old medical data", "B. Implicit bias — the training data reflected historical healthcare disparities, encoding those patterns into the algorithm", "C. Confirmation bias from the development team", "D. False consensus bias from the product manager"],
            "answer": 1,
            "explanation": "Implicit bias in training data means the system learned to perform better for groups that were historically better represented in medical research — reproducing and automating systemic inequities."
        }
    },
    {
        "id": 6,
        "slug": "sunk-cost-fallacy",
        "name": "Sunk Cost Fallacy",
        "color": "#E17055",
        "icon": "💸",
        "tagline": "Past investment shouldn't drive future decisions — but it does.",
        "see_it": {
            "headline": "Why do users keep a subscription they never use?",
            "scenario": "A user signed up for a $99/year creative software subscription:",
            "bullets": [
                "📅 January: Used it twice. 'I'll get into it.'",
                "📅 April: Used it once. 'I paid for this, I should use it.'",
                "📅 August: Never opened it. 'Can't cancel, I paid for the year.'",
                "📅 December: Renewal email. 'I'll definitely use it next year.'",
                "🔄 Renews automatically. Cycle repeats for 3 years."
            ],
            "prompt": "The user hasn't gotten value in 3 years. Why don't they cancel?"
        },
        "name_it": {
            "reveal": "The money already spent makes future decisions feel 'wasteful' — even when cutting losses is rational.",
            "definition": "The sunk cost fallacy is the tendency to continue an endeavor because of previously invested resources (time, money, effort) rather than future value.",
            "what_happens": "Yearly billing creates psychological lock-in → canceling 'wastes' what was paid → user stays subscribed → company benefits from inertia rather than value.",
            "ux_consequence": "Dark patterns exploit sunk cost: progress bars that show how much you've done, streaks in apps (lose your 200-day streak!), hard cancellation flows. These manipulate users into continuing against their own interests.",
            "rule": "RULE: Ask — 'Are we retaining users because we provide value, or because we've engineered sunk cost pressure?'"
        },
        "practice": {
            "scenario": "A fitness app shows 'You've logged 180 days! Don't break your streak!' when users try to cancel their subscription. Cancel rates drop 40%.",
            "question": "What ethical concern does this UX pattern raise?",
            "options": ["A. Streaks are a useful motivational feature with no ethical concerns", "B. The streak notification exploits sunk cost fallacy to manipulate users into staying against their own interests", "C. 180 days is too short to trigger sunk cost feelings", "D. The app should show a longer streak to be more effective"],
            "answer": 1,
            "explanation": "Using a streak to deter cancellation exploits sunk cost fallacy — the user's fear of 'losing' past progress overrides rational evaluation of whether the subscription currently serves them."
        }
    }
]

QUIZ_QUESTIONS = [
    {
        "id": 1,
        "scenario": "An e-commerce site shows users product reviews sorted by 'most relevant' — which turns out to mean reviews most similar to what similar users have previously liked. A user looking for an unbiased view of a product only sees 5-star reviews.",
        "question": "Which cognitive bias is this UX pattern exploiting?",
        "options": [
            "Recency Bias — showing the newest reviews first",
            "Confirmation Bias — surfacing content that matches prior preferences",
            "Primacy Bias — making positive reviews appear first",
            "Sunk Cost Fallacy — the user already spent time on the page"
        ],
        "answer": 1,
        "explanation": "By showing only reviews that match the user's prior behavior, the system confirms their existing positive expectations — a textbook confirmation bias feedback loop."
    },
    {
        "id": 2,
        "scenario": "A product manager skips user testing because 'we all agree the interface is intuitive.' The app launches to terrible reviews from non-technical users who can't navigate it.",
        "question": "Which bias led to this decision?",
        "options": [
            "Sunk Cost Fallacy — they invested so much in building it",
            "Primacy Bias — they saw early positive internal feedback",
            "False Consensus Bias — assuming all users share the team's mental model",
            "Implicit Bias — the team had unconscious assumptions about users"
        ],
        "answer": 2,
        "explanation": "The PM assumed the team's experience of 'intuitive' was universal — the definition of false consensus bias. Non-technical users have fundamentally different mental models."
    },
    {
        "id": 3,
        "scenario": "A banking app's account creation flow is smooth for 15 steps, but the final identity verification step is clunky and slow. User satisfaction scores are very low despite the overall process being well-designed.",
        "question": "Which bias explains why the last step has such outsized impact on satisfaction?",
        "options": [
            "Primacy Bias — first impressions are everything",
            "False Consensus Bias — designers assumed verification was easy",
            "Implicit Bias — the verification system was designed for certain users",
            "Recency Bias — the final experience dominates memory and overall judgment"
        ],
        "answer": 3,
        "explanation": "Recency bias means the last touchpoint disproportionately shapes the user's overall memory. A poor final step overwrites 15 smooth steps in the user's perception."
    },
    {
        "id": 4,
        "scenario": "A language learning app shows 'You're on a 47-day streak! Completing today's lesson protects your streak.' Users report feeling anxious and obligated rather than motivated, but they don't cancel.",
        "question": "Which bias is the app leveraging to retain users?",
        "options": [
            "Recency Bias — the recent streak feels more valuable",
            "Sunk Cost Fallacy — users don't want to lose past effort invested in the streak",
            "Primacy Bias — early habit formation created the streak",
            "Confirmation Bias — users who started believe they'll finish"
        ],
        "answer": 1,
        "explanation": "The streak represents accumulated past effort — a sunk cost. The fear of 'losing' 47 days of work drives users to continue even when it causes anxiety, regardless of current value."
    },
    {
        "id": 5,
        "scenario": "A voice assistant consistently mishears commands from users with non-American English accents. The development team, based in California, had tested exclusively with American English speakers and considered it 'working perfectly.'",
        "question": "Which bias is embedded in this system?",
        "options": [
            "Confirmation Bias — the team confirmed their own tests",
            "Primacy Bias — the first training data was American English",
            "Implicit Bias — the system encoded assumptions about who the 'default' user is",
            "False Consensus Bias — the team assumed their accent was universal"
        ],
        "answer": 2,
        "explanation": "Implicit bias in the training data and testing process encoded an assumption that American English is the standard — systematically excluding users with other accents."
    },
    {
        "id": 6,
        "scenario": "A travel booking app greets new users with an immersive 'dream destination' video before the signup form. Despite identical conversion rates at each form step, users who see the video complete 2x more bookings overall.",
        "question": "Which bias explains why the video improves overall completion?",
        "options": [
            "Recency Bias — users remember the last screen they saw",
            "Sunk Cost Fallacy — users feel committed after watching the video",
            "Primacy Bias — the inspiring first impression positively frames the entire experience",
            "False Consensus Bias — everyone wants to travel"
        ],
        "answer": 2,
        "explanation": "Primacy bias means the emotional first impression (the dream destination video) positively primes users, making them interpret the subsequent signup friction more charitably and persist through it."
    }
]

# ── Session helpers ────────────────────────────────────────────────────────────
def init_session():
    if "started_at" not in session:
        session["started_at"] = datetime.now().isoformat()
        session["learn_log"] = {}   # { "1": {"entered_at": ..., "left_at": ...} }
        session["quiz_answers"] = {}  # { "1": {"selected": 2, "correct": True, "time": ...} }

# ── Routes ─────────────────────────────────────────────────────────────────────
@app.route("/")
def home():
    session.clear()
    return render_template("home.html")

@app.route("/start", methods=["POST"])
def start():
    init_session()
    return redirect(url_for("learn", lesson_num=1))

@app.route("/learn/<int:lesson_num>")
def learn(lesson_num):
    init_session()
    if lesson_num < 1 or lesson_num > len(BIASES):
        return redirect(url_for("quiz", question_num=1))
    bias = BIASES[lesson_num - 1]
    total = len(BIASES)
    # log entry time
    log = session.get("learn_log", {})
    key = str(lesson_num)
    if key not in log:
        log[key] = {"entered_at": datetime.now().isoformat(), "bias": bias["name"]}
    else:
        log[key]["re_entered_at"] = datetime.now().isoformat()
    session["learn_log"] = log
    return render_template(
        "learn.html",
        bias=bias,
        lesson_num=lesson_num,
        total=total,
        bias_json=json.dumps(bias)
    )

@app.route("/learn/<int:lesson_num>/leave", methods=["POST"])
def leave_lesson(lesson_num):
    """Record when user leaves a lesson page."""
    log = session.get("learn_log", {})
    key = str(lesson_num)
    if key in log:
        log[key]["left_at"] = datetime.now().isoformat()
    session["learn_log"] = log
    return jsonify({"status": "ok"})

@app.route("/quiz/<int:question_num>")
def quiz(question_num):
    init_session()
    if question_num < 1 or question_num > len(QUIZ_QUESTIONS):
        return redirect(url_for("results"))
    q = QUIZ_QUESTIONS[question_num - 1]
    total = len(QUIZ_QUESTIONS)
    return render_template(
        "quiz.html",
        question=q,
        question_num=question_num,
        total=total,
        question_json=json.dumps(q)
    )

@app.route("/quiz/<int:question_num>/answer", methods=["POST"])
def submit_answer(question_num):
    """Record quiz answer and return correctness."""
    data = request.get_json()
    selected = data.get("selected")
    q = QUIZ_QUESTIONS[question_num - 1]
    correct = (selected == q["answer"])
    answers = session.get("quiz_answers", {})
    answers[str(question_num)] = {
        "selected": selected,
        "correct": correct,
        "answered_at": datetime.now().isoformat()
    }
    session["quiz_answers"] = answers
    return jsonify({
        "correct": correct,
        "correct_index": q["answer"],
        "explanation": q["explanation"]
    })

@app.route("/results")
def results():
    init_session()
    answers = session.get("quiz_answers", {})
    total = len(QUIZ_QUESTIONS)
    score = sum(1 for a in answers.values() if a.get("correct"))
    details = []
    for i, q in enumerate(QUIZ_QUESTIONS):
        key = str(i + 1)
        a = answers.get(key, {})
        details.append({
            "question_num": i + 1,
            "scenario": q["scenario"][:120] + "...",
            "selected": a.get("selected"),
            "correct_index": q["answer"],
            "correct": a.get("correct", False),
            "selected_text": q["options"][a["selected"]] if a.get("selected") is not None else "Not answered",
            "correct_text": q["options"][q["answer"]]
        })
    learn_log = session.get("learn_log", {})
    return render_template("results.html", score=score, total=total, details=details, learn_log=learn_log)

@app.route("/api/session-data")
def session_data():
    """Debug endpoint to see stored session data."""
    return jsonify({
        "started_at": session.get("started_at"),
        "learn_log": session.get("learn_log", {}),
        "quiz_answers": session.get("quiz_answers", {})
    })

if __name__ == "__main__":
    app.run(debug=True, port=5000)
