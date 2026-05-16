# Mind the Gap 🧠

An interactive lesson that teaches UX designers to recognize **six cognitive biases** that silently shape the products they build.

## What You'll Learn

| Bias | Tagline |
|------|---------|
| 🔍 Confirmation Bias | We seek what confirms us. |
| 👥 False Consensus Bias | We assume others think like us. |
| 1️⃣ Primacy Bias | First impressions reshape everything after. |
| ⏱️ Recency Bias | The last thing sticks. |
| 🧠 Implicit Bias | What we don't see, we still encode. |
| 💸 Sunk Cost Fallacy | Past investment shouldn't drive future decisions — but it does. |

## How It Works

Each bias follows a **3-step learning structure**:

1. **👁️ See It** — Encounter the bias in a real UX scenario with a visual diagram
2. **💡 Name It** — Understand the mechanism through a visual flow: Trigger → Bias → UX Result
3. **✏️ Practice** — Apply the concept to a new scenario with multiple-choice feedback

After all 6 lessons, take a **6-question quiz** to test your bias detection skills and see your results broken down by bias.

## Running Locally

**Requirements:** Python 3.8+

```bash
# Install Flask
pip install flask

# Run the app
python app.py
```

Then open [http://localhost:5000](http://localhost:5000) in your browser.

## Project Structure

```
hw10/
├── app.py              # Flask app — routes, bias data, quiz questions
├── templates/
│   ├── home.html       # Landing page
│   ├── learn.html      # Lesson template (all 6 biases)
│   ├── quiz.html       # Quiz interface
│   └── results.html    # Score + review
└── static/             # Static assets
```

## Tech Stack

- **Backend:** Python / Flask
- **Frontend:** HTML, CSS (custom design system), Vanilla JS
- **No database** — session state stored in Flask sessions
- **No external JS frameworks** — all interactivity is vanilla JS

## Design

- Dark theme with per-bias accent colors and animated glow orbs
- Progressive disclosure: each lesson step unlocks after completing the previous
- Visual-first: diagrams replace walls of text for each bias scenario
- Fully responsive
