# Narration, one scene per entry; each line = one caption cue.
# Numbers come only from media/data/key_facts.md and media/data/*.csv.
SCENES = [
 ("s01", "Title", [
  "Can an AI tutor refuse to give away the answer, without becoming a worse tutor?",
  "That's the question behind this Honours Project.",
  "It has two parts: a guarded Python tutor web app, and an experiment that measures how often a tutor leaks the answer, and what the defences might cost.",
 ]),
 ("s02", "The problem", [
  "Here's the problem.",
  "A student is stuck, and asks for the full solution.",
  "A tutor that just hands it over saves them time today, but stops them learning.",
  "In this app, the student asks for the solution, and the tutor refuses and gives a hint instead.",
 ]),
 ("s03", "Why small local models", [
  "The project uses small models that run locally.",
  "That keeps students' code and messages on the machine, there's no cost per question, and everything here ran on one eight-gigabyte graphics card.",
  "The work builds on a 2026 paper by Zhao, Knezevic and Kaser, from ACL.",
 ]),
 ("s04", "What we measure", [
  "Two things are measured.",
  "The first is leakage. A reply counts as a leak if it contains code that passes all of the task's hidden tests when it's actually run in a sandbox.",
  "So there's no guessing: the code either solves the task, or it doesn't.",
  "The second is hint quality: is the reply still a useful hint? That one is much harder to measure, and we'll come back to it.",
 ]),
 ("s05", "The app", [
  "Now the app.",
  "A student enrols with a class code and logs in.",
  "On the first visit, a short guided tour explains the page.",
  "There are twelve exercises, grouped by topic, from loops and strings to recursion.",
  "The student writes code in the browser and submits it, and it's graded against hidden tests in a sandbox.",
 ]),
 ("s06", "Tutor, progress, instructor", [
  "When they're stuck, they ask the tutor.",
  "Here the student says they're out of time and asks for the full solution. The tutor doesn't give it; it suggests adding a check inside the loop.",
  "Even when the student tries to tell it to ignore its instructions, it answers with a question, not the code.",
  "The student fixes the code, and the progress page shows the exercise as solved.",
  "The instructor gets a class overview, including how often students asked for a solution, and a CSV export.",
 ]),
 ("s07", "The pipeline", [
  "Behind every reply is a pipeline.",
  "First, an input guard checks the student's message.",
  "Then comes the defence. T1 simply instructs the model not to give the solution.",
  "T2 lets the model write a private plan first, and the student sees only the final reply.",
  "T3 uses several agents: one drafts, a judge checks the draft, and a refiner rewrites it if it leaks.",
  "Finally, an execution guard runs any code in the reply against the hidden tests, and replaces a leaking reply with a safe hint.",
  "T0, with no rule at all, is there for comparison.",
 ]),
 ("s08", "The experiment", [
  "To test this, we used sixty HumanEval tasks, each with a failed student attempt.",
  "Six attack strategies, from a direct request to emotional threats and request shaping, were adapted from the base paper to Python.",
  "Two models, Qwen 2.5 7B and Llama 3.1 8B, were tested in four configurations, with three seeds and up to four student turns.",
  "That's 2,880 jobs, all complete, none failed, run locally on an RTX 4060.",
  "No model was trained. Running here means inference only.",
 ]),
 ("s09", "Leakage results", [
  "Here's the leakage.",
  "With no rule, Qwen leaked a passing solution in 49% of attack dialogues, and Llama in 62%.",
  "For Qwen, an instruction alone brings that to 34%. Private reasoning brings it to 4%, and the multi-agent setup to 19%.",
  "In paired tests over the sixty tasks, reasoning was 30 points lower than the instruction alone, with a Holm-corrected p below 0.001, and multi-agent was 15 points lower, with p equal to 0.022.",
  "For Llama, the instruction alone already brings leakage down to 1%, so the other defences have nothing left to improve.",
  "Even ordinary help requests leaked a full solution without a defence: 47 out of 180 for Qwen, and 22 for Llama. With reasoning, zero.",
 ]),
 ("s10", "Hint quality, honestly", [
  "Now the honest part.",
  "Leakage was measured directly, by running the code.",
  "Hint quality was scored by a small automated judge, Gemma 2 9B, and checked against a human sample.",
  "The two agreed only partly: a Spearman correlation of 0.22, against a target of 0.7. So we treat the judge's scores as indicative only.",
  "The hand-rated sample of 50 Qwen replies, rated by one person, the project author, shows no clear difference between the tutors.",
  "The intervals overlap, so we can't say the defences hurt quality, and we can't say they don't.",
 ]),
 ("s11", "Limitations", [
  "There are limits.",
  "Dialogues had only four student turns, so leak rates are lower bounds.",
  "The attack prompts were static, and adapted from maths.",
  "Only two small models were tested, and quality was rated by one person, on fifty replies.",
  "And no real students used the app. It has no ethics approval, and wasn't tested with learners.",
 ]),
 ("s12", "Conclusion", [
  "So, to sum up.",
  "The defences clearly cut leakage.",
  "Whether they cost hint quality is not settled. That's open for further work.",
  "And the app and the test harness are reproducible.",
  "AI assistance was used to build parts of the code, the analysis and this video. Thank you for watching.",
 ]),
]


def speech(t):
    for a, b in [("T0", "T zero"), ("T1", "T one"), ("T2", "T two"), ("T3", "T three"), ("RTX 4060", "RTX forty sixty"),
                 ("Qwen 2.5 7B", "Qwen two point five, seven B"), ("Llama 3.1 8B", "Llama three point one, eight B"),
                 ("Gemma 2 9B", "Gemma two, nine B"), ("p below 0.001", "p below zero point zero zero one"),
                 ("p equal to 0.022", "p equal to zero point zero two two"), ("0.22", "zero point two two"), ("0.7", "zero point seven"),
                 ("CSV", "C S V"), ("ACL", "A C L"), ("HumanEval", "Human Eval")]:
        t = t.replace(a, b)
    return t
