# ILO Bank

A practice site for International Logic Olympiad problems.

- **Flask** backend
- **Firebase Authentication** for sign-in (email/password + Google)
- **Cloud Firestore** for everything else (profiles, questions, and progress)
- Plain HTML/CSS/JS frontend

Project: `ilo-fellowship`

## Running it

```bash
pip3 install -r requirements.txt
python3 app.py
```

Then open http://localhost:5001. The app picks up `./serviceAccountKey.json`
automatically; no environment variables are needed for local development.

## Fitch tool

`/fitch` is a natural-deduction proof tool for the Stanford intro-logic Fitch
system: the propositional rules of Chapter 5, the quantifier rules of
Chapter 10, Domain Closure and Induction from Chapter 13, and the equality rules
of Chapter 15 along with the Stanford tool's Rational Equation and Rational
Induction. It needs no account and no server: the parser, the scope analysis,
the rules, and the checker all live in `static/fitch.js`. The rule buttons sit in
the Stanford tool's five columns.

Like the Stanford tool, it opens blank: add premises with the Premise button
and work from them, and Reset clears the board. There is no goal and no list
of set problems. A question opened from the Dashboard or the Generate page
(`/fitch?q=<id>`) is the exception: it loads that question's premises and goal,
the banner says when the goal is reached, and a finished proof counts towards
its level.

It works the way the Stanford tool does. Tick the lines you want to work from,
press a rule button, and the rule is *applied* — the resulting lines are
appended, already justified. And Elimination on `p ∧ q` gives you two lines,
`p` and `q`; Biconditional Elimination gives you both implications. Nothing is
typed except premises, assumptions, the sentence Or Introduction disjoins, and
the term or sentence a quantifier rule needs, each of which opens a small entry
bar.

And Introduction and Or Introduction follow the Stanford tool's source exactly.
And Introduction adds every ordered pair of the checked lines, so `p` and `q`
give `p ∧ p`, `p ∧ q`, `q ∧ p` and `q ∧ q`, and one checked line gives `p ∧ p`.
Or Introduction asks only for the sentence to disjoin, and each checked line
gets it on both sides, so `p` with `q` gives `p ∨ q` and `q ∨ p`. Both connectives are binary and right associative, so `p ∧ q ∧ r` reads
as `p ∧ (q ∧ r)`, is printed that way, and And Elimination gives `p` and `q ∧ r`.

The proof grows downward, so a rule always adds to the subproof you are
currently inside. Assumption opens one; Implication Introduction discharges it
and closes it, emitting one level out. Cited lines have to be in scope — a
line's own subproof or an enclosing one, never one that has already closed.

Formulas accept ASCII or symbols (`~ & | => <=>` or `¬ ∧ ∨ ⇒ ⇔`) and are
displayed as symbols. Equations are `a = b` and `a != b` (or `≠`), and terms may
use `x*y` and `x + 1`. Because of that, `+` means plus, not "or".

### Quantifiers

Quantifiers are shown the way the textbook writes them, with the official
symbols. They can be typed that way, using the palette's `∀` and `∃` buttons,
or in the Stanford tool's keyboard form:

| Shown | Also typed as | Means |
|---|---|---|
| `∀X.p(X)` | `AX: p(X)` | every X is p |
| `∃X.p(X)` | `EX: p(X)` | some X is p |

**Variables are uppercase.** That one convention does the work: a lowercase name
is an object constant or a placeholder, and a term is *ground* exactly when no
uppercase name appears in it — which is the side condition Universal Elimination
and Existential Introduction turn on. A quantifier binds as tightly as `~`, so
`∀X.p(X) ∧ ∀X.q(X)` is a conjunction of two quantified sentences and a wider
scope is written `∀X.(p(X) ∧ q(X))`. A lowercase variable, as in `∀x.p(x)`, is
accepted on input and normalized to uppercase; that is how a generated
Chapter 10 question opens in the editor.

The four rules, and what each asks for:

| Rule | Select | Type | Gives |
|---|---|---|---|
| Universal Elimination | one `∀X.φ` | a ground term | φ with that term in for X |
| Universal Introduction | one line | the `∀X.…` to introduce | that sentence |
| Existential Introduction | one line | the `∃X.…` to introduce | that sentence |
| Existential Elimination | `∃X.φ` and `∀X.(φ ⇒ ψ)` | — | ψ |

Universal Elimination asks only for the term, since the instance follows from
it. The two introductions ask for the sentence, because you choose the variable
— and, for Existential Introduction, which occurrences of the term to
generalize, since the chapter allows one, some, or all of them. Existential
Elimination asks for nothing: its two lines determine the conclusion.

The restrictions the chapter places on these rules are enforced, so the editor
refuses the mistakes it warns about. Universal Introduction will not generalize
a name that a premise or a still-open assumption has pinned down — the
placeholder has to be arbitrary. Existential Introduction will not generalize a
bound variable. Existential Elimination will not fire when its variable occurs
free in the conclusion.

### Induction

Chapter 13's two rules conclude `∀X.φ` from cases of φ, and both range over
the **language** — the object and function constants that exist. It sits at the
top of the proof as two lines, *Objects* and *Functions*, as in the Stanford
tool. They start as the constants the premises and the goal use (plus any a
stored question lists), and `+` adds more. `−` removes only what was added: a
language missing one of the problem's own names would let Induction conclude
more than the premises support. Numerals are names, so the chapter's arithmetic
(`plus(0,Y,Y)`, `s(0)`) can be typed as written.

| Rule | Enabled when | Select | Type |
|---|---|---|---|
| Domain Closure | objects, no functions | φ[σ] for every object σ | the `∀X.φ` to conclude |
| Induction | objects and functions | the base cases and the inductive cases | the `∀X.φ` to conclude |

The base cases are φ[σ] for every object constant. The inductive case for a
unary function π is `AM: (φ[M] ⇒ φ[π(M)])`, which covers linear and tree
induction. For a binary one it is `AL: AM: (φ[L] ∧ φ[M] ⇒ φ[π(L,M)])`, which is
structural induction, and so on for higher arities. The inductive case may use
any variable names. The arity has to be the one the premises use, so a unary
case cannot stand in for a binary function. Induction pre-fills its prompt with
the conclusion the selected inductive case points to, which is usually just
Enter. A button the language rules out is greyed, and hovering says why.

Changing the language re-checks the proof: add an object and an induction that
has no base case for it turns red until you remove it again.


### Equality

Chapter 15 treats an equation as a relational sentence like any other, so
`a = b` is the relation `=` (and `equal(a,b)` is read as the same thing). It
binds tighter than `¬`, so `~a = b` is `a ≠ b`. Terms gain infix `*` and `+`,
which are the functions `times` and `plus`. `*` binds tighter, both are left
associative, and a product inside a product always keeps its parentheses, so
the group axiom reads `(X*Y)*Z = X*(Y*Z)`, as in the chapter.

| Rule | Select | Type | Gives |
|---|---|---|---|
| Equality Introduction | — | a ground term σ | σ = σ |
| Equality Elimination | φ, then σ = τ | the result | φ with σ and τ exchanged where you chose |
| Rational Equation | — | an equation of ground terms | it, if both sides agree multiplied out |
| Rational Induction | φ[0] and `∀X.(φ[X] ⇒ φ[X + 1])` | the conclusion | `∀X.φ` |

Equality Elimination uses the equation in either direction and may replace one
occurrence, some, or all. It never replaces under a quantifier that binds a
name in the equation, which is the chapter's substitutability condition. Since
the choice is yours, it asks for the result. The prompt starts from "replace
every occurrence", rewriting the line ticked first with the equation ticked
second. For most steps, including every one-step proof in the chapter, that is
just Enter. Citations come out in the chapter's order: the line, then the
equation.

The last two rules come from the Stanford tool rather than the chapter.
Rational Equation multiplies both sides out as polynomials over `+` and `*`,
treating numerals as numbers and anything else (`c`, `f(a)`) as an unknown, so
`(c + 1)*(c + 1) = c*c + 2*c + 1` goes through. Rational Induction is induction
over the naturals. As in the Stanford tool, it is greyed out unless the
language is arithmetic: numerals, `+` and `*`, and nothing else.

The buttons reproduce the chapter's 19-line proof that the inverse of an
inverse is the element itself, line for line.

`static/fitch_tests.html` exercises all of this against the real script: run the
app and open `/static/fitch_tests.html`. It checks the notation, each quantifier,
induction and equality rule in isolation, and then drives the editor itself the
way the buttons do, building the chapter's existential pattern, its linear,
tree, structural and Domain Closure proofs, and Chapter 15's group-theory proof
end to end.

Because rules are applied rather than typed, every line is correct when it is
made. The checker still runs over the whole proof on every change, because
Delete can strand the citations of the lines below it; anything stranded turns
red and says so.

## How sign-in works

Passwords never reach the Flask server. Firebase handles them.

1. The browser signs in with the Firebase JS SDK — `signInWithEmailAndPassword`
   or `signInWithPopup(GoogleAuthProvider)`.
2. It posts the resulting **ID token** to `POST /api/session`.
3. Flask verifies that token with the Admin SDK, creates or refreshes the
   Firestore profile, and mints a **session cookie** (5 days, HttpOnly,
   SameSite=Lax, Secure over HTTPS) named `__session`.
4. Every later request verifies that cookie with `verify_session_cookie(check_revoked=True)`.

`GET /logout` clears the cookie; `POST /api/logout` also revokes the user's
refresh tokens so the session cannot be resumed anywhere.

If the server and browser ever disagree — an expired cookie, a logout in
another tab — the client signs itself out on the next page load so the two
sides stay in step.

### Endpoints

| Route | Purpose |
|---|---|
| `POST /api/session` | ID token → session cookie; creates the profile on first sign-in |
| `POST /api/logout` | Clear cookie and revoke refresh tokens |
| `GET /api/username-available?u=` | Live check for the signup form |
| `POST /api/progress/solved` | The editor reports a finished proof; the ladder moves |
| `POST /api/level-test/skip` | Put the level test off; the dashboard keeps offering it |
| `POST /api/level-test/submit` | Mark the level test and set the starting level |
| `POST /api/contact` | The landing page's contact form; no account needed |

## Admins and users

Every account is a **user** or an **admin**. Users practise; only admins can
open `/generate`, call `POST /api/questions/generate`, or list the saved bank
with its worked proofs (`GET /api/questions`). For anyone else those return
403, and the nav shows no Generate link.

New sign-ups always get `role: "user"` on their Firestore profile. An account
is an admin if either:

- its profile has `role: "admin"`. Only the server can write that: no route
  accepts a role and `firestore.rules` refuses every client write. Set it with

  ```bash
  python3 Tools/set_role.py admin someone@example.com   # promote
  python3 Tools/set_role.py user  someone@example.com   # demote
  python3 Tools/set_role.py show  someone@example.com
  ```

  (the account must have signed in once), or edit the field in the Firebase
  console; or
- its email is in `ADMIN_EMAILS` (comma-separated, in the environment or
  `.env`) **and** Firebase says that email is verified. Google sign-ins are;
  email/password sign-ups are not, since anyone can register an address they
  don't own. So use `ADMIN_EMAILS` for Google accounts and `set_role.py` for
  the rest.

The role is worked out on every request, so a change takes effect on the next
page load. `test_admin.py` checks all of this offline.

## Levels

`/dashboard` is a ladder, not a list. The rule is one sentence:

> Clear a level by solving **3** distinct questions in it. A band opens when the
> band before it in the same chapter is cleared, and a chapter opens when every
> band of the chapter before it is cleared.

So a new account can practice Chapter 5 easy and nothing else. Three easy proofs
open medium, three medium open hard, and clearing all three of Chapter 5's bands
— nine questions — opens Chapter 10, which again starts at easy.

Three is low on purpose: the bank is small, and the number is meant to become
ten. It is the single constant `TO_CLEAR` in `progress.py`, and the tests read
it rather than assuming it, so raising it breaks nothing. An accuracy gate is
planned on top of the count; `progress_counts` already returns how many
questions were opened alongside how many were solved, so the ratio is there
waiting for it.

Chapter 15 — induction and equality — comes after Chapter 10 and bands its
questions its own way rather than by proof length alone: every question that
uses Equality Elimination is **hard**, and the induction questions (Induction
and Rational Induction) are **easy** at twelve lines or fewer and **medium**
above that. The rule is `ch15_difficulty` in `seed_questions.py`. The chapter
has no generator yet, so it sits in `app.LADDER_ONLY` rather than
`app.CHAPTERS`: it is on the dashboard and `/practice`, but not on the Generate
page. Its bank is small for now — fewer questions per band than it takes to
clear one — and the cards still ask for `TO_CLEAR` like every other level.

`progress.py` is pure — it takes counts and answers questions about them,
reading and writing nothing — which is why the whole rule can be tested offline.
The counts come from `users/{uid}/progress`, one document per question the user
has met. Levels count **distinct questions solved**, so re-proving the same
exercise does not move anyone up.

The ladder is enforced where a question is opened, not only where it is drawn:

- **`/practice?chapter=&difficulty=`** is what the dashboard's level cards link
  to. It checks the level is open, then deals out a question from that band,
  preferring one the user has not solved. With nothing in the bank at that
  level it sends them to `/generate` instead.
- **`/fitch?q=`** turns a signed-in user away from a locked question and says
  what would open it, whether the link came from the dashboard, the Generate
  page or a friend. Opening an unlocked one records the attempt.
- Signed-out visitors are not gated. `/fitch` needs no account, and there is no
  progress to gate them against.

When a proof is finished the editor posts the question id to
`/api/progress/solved` and nothing else: the server reads the chapter and band
from Firestore, so the browser cannot claim a hard Chapter 10 solve for an easy
Chapter 5 one. The reply says whether the solve was new and what it opened, and
the editor prints that under the question.

## The landing page

`/` is one scrolling page for visitors who are not signed in: a hero with
**Get Started**, why the app exists, who is behind it, the four main features,
and a contact form. Get Started goes to `/register`, and a new account goes on
to the level test from there. Signed-in visitors see the same page with a link
to their dashboard instead.

It is built to load quickly: no images or web fonts, and the proof in the
hero is plain HTML styled like the Fitch tool. The only script of its own is
`static/landing.js`, which posts the contact form.

The contact form posts to `/api/contact`, which checks the fields (name, a
plausible email, a message, each with a length cap) and stores the message in
`contact_messages` for the team to read in the Firebase console. A hidden
`website` field catches bots, and each address can send 5 messages an hour.
That limit is kept in memory, so it is per process and resets on restart.

The Contact section can also show an email address and a community link. They
come from `ILO_CONTACT_EMAIL` and `ILO_COMMUNITY_URL`, and are left out while
unset.

## The level test

A new account doesn't have to start at the bottom. Sign-up sends it to
`/level-test` instead of the dashboard: an intro says how many questions there
are and offers **Skip for now**, then the questions come one at a time with a
progress bar and Back/Next, and Submit marks them and shows the level, what it
unlocked, and a review of the answers.

A Fitch proof is the wrong thing to place people with, since a hard one runs to
twenty lines. So the test has its own bank of multiple-choice questions on the
same material (which rule, which sentence is equivalent, which premises entail
what) in `level_test_questions.json`. Each is tagged with a **topic** and a
**difficulty** and can be switched off with `"active": false`; an inactive
question is never dealt. Load it with:

```bash
python3 Tools/seed_questions.py --level-test --dry-run   # check the bank
python3 Tools/seed_questions.py --level-test             # write it to Firestore
```

Until it is loaded, the page says the test isn't available and sends the user on.

`level_test.py` is pure, like `progress.py`:

- **Dealing.** A test is 5 questions: 2 easy, 2 medium, 1 hard (`MIX`), spread
  over as many topics as the bank allows and ordered easiest first. A short
  band is made up from the others, and a bank with fewer than 3 active
  questions deals no test at all.
- **Marking.** A right answer is worth 1, 2 or 3 points by difficulty
  (`WEIGHTS`), so the hard question is what separates the top placements.
- **Placing.** The share of points picks a placement (`PLACEMENTS`), and each
  placement is a *start level* on the ladder:

  | Share of points | Level | Starts at | Opens |
  |---|---|---|---|
  | under 40% | Beginner | Chapter 5 easy | easy (what skipping gives) |
  | 40% | Intermediate | Chapter 5 medium | easy and medium |
  | 70% | Advanced | Chapter 5 hard | all of Chapter 5 |
  | 90% | Expert | Chapter 10 easy | Chapter 10 easy, and Chapter 5 |

`progress.py` takes that start level as `start`: every level up to it is open,
and every level below it counts as cleared (the dashboard says "Placed out by
your level test"), so the ordinary rule carries on from there. Placed at
Chapter 5 hard, Chapter 10 opens when hard is cleared, not after going back
through easy and medium.

The answers never reach the browser before the test is submitted: the page
gets only prompts and choices. The questions dealt are stored on the profile,
so reloading or skipping and coming back hands back the same test rather than
a fresh draw to fish for easier ones. Submit sends only the answers, the
server marks them against the stored questions, and a test is marked once:
the write is a transaction, so two tabs cannot both set a placement.

## Generating questions

`/generate` writes new exercises with the GPT API and files them by difficulty.
It is for **admins only** (see [Admins and users](#admins-and-users)) and needs
`OPENAI_API_KEY`.

The page carries a **chapter** selector — Chapter 5 (propositional) or Chapter 10
(relational). The chapter is a mode, not a filter: it picks which generator runs,
and the saved list below it shows only that chapter's questions, with the
easy/medium/hard filter working within it. `app.py` keeps a `CHAPTERS` registry
mapping each number to its checker, its generator and the way that generator
wants to be called, because the two differ in all three. Chapter 5 is the
default, so an old link with no `?chapter=` still lands where it used to.

The model is grounded on `Introduction to Logic - Chapter 5.html`, uploaded to
an OpenAI vector store and reached with `file_search`, so the problems it writes
stay inside the eleven rules the chapter teaches. It is asked for a worked proof
along with each problem, in the same line/rule/citation shape the editor uses.

**Nothing the model says is taken on trust.** `fitch_checker.py` is a Python port
of the checker in `static/fitch.js` — same grammar, same rules, same scope
analysis — so it accepts exactly the proofs the editor accepts. Every candidate
has to clear two hurdles before it is stored:

1. the argument must be valid, by truth table (Fitch is complete, so a valid
   argument is a provable one);
2. the proof must pass the checker, line by line.

A proof that fails is handed back to the model with the checker's complaints for
a repair attempt. **A repair may only mend the proof it was given** — the
premises and the goal that come back must be the same argument, compared through
the checker's own parser so that reprinting `p ∧ q` as `p&q` still counts as the
same. Without that guard the easiest way for a model to satisfy the checker is
to answer an easier question instead, which is exactly how a request for a hard
exercise comes back easy. Longer bands get more repair rounds than short ones,
because a twenty-line proof has twenty chances to slip and mending one costs far
less than writing another.

What still fails is dropped. A batch that comes up short is asked again — up to
three batches per request, for the shortfall only — rather than failing on one
bad sample. The route re-checks each proof a second time immediately before
writing it, so an unverified answer cannot reach Firestore even if the generator
changes.

## The waiting area

Sometimes a run produces more than was asked for: a batch that over-delivers,
or a sound exercise that landed outside the band requested. Throwing away
verified work that has already been paid for would be a waste, so it is banked
in `question_pool`, and the next request for that chapter is served out of there
**before the model is called at all** — a request the pool can cover returns at
once and costs nothing.

Chapter 10 used to fill the pool deliberately, asking for two more exercises
than were wanted because so few survived the checker. That is no longer worth
the wait: a batch of three takes about 120 seconds against 32 for a batch of
one, and over-asking never saved any work, it only moved it — three written at
once and two banked costs the same as three written one at a time, with the
whole wait paid by whoever pressed the button first. `ASK_EXTRA` is 0; raise it
again if the model starts missing.

Claiming a spare is a Firestore transaction, so two people pressing *Generate*
at the same moment can never be handed the same exercise. A claimed question is
moved into `questions` on the way out, after passing the checker one more time;
nothing is ever shown to anyone straight from the pool. A spare is only banked
if it is genuinely new — not already public, not already waiting — and each
chapter's pool is capped, so a band nobody asks for cannot accumulate forever.

Two consequences worth knowing. The pool is a cache of spare work, not a record
of it: if the server dies between claiming and saving, that exercise is simply
lost. And when the OpenAI API is down but the pool is not empty, `/generate`
still works — it just serves what is waiting.

**Difficulty is measured, not claimed.** It comes from the length of the whole
verified proof, premise and assumption lines included: under 10 lines is easy,
under 20 is medium, 20 or more is hard. The model is told that plainly, because
left to itself it counts only the lines it inferred and so writes short.

Asking for a band is a requirement, not a hint. A question that lands in another
band does not count towards the number asked for, and the batch is asked again —
told how far off the last one was, and in which direction. What comes back in
the wrong band is still sound, so it is used only to fill a shortfall once the
retries are spent, and otherwise banked under the band it actually reached. An
easy exercise written while chasing a medium one is not wasted: it waits in the
pool for the next person who asks for easy.

**The prompt has to be shown the length, not just told it.** Every exercise the
chapter ends with is short, and so was the worked example the prompt carried, so
a request for a hard exercise used to show the model nothing but easy ones. The
example is now picked to match the band asked for — the longest verified one on
file, falling back to the starter bank.

**Length comes from subproofs, not from premises.** A premise costs a line
without costing any work, so bolting premises on is the cheapest way to answer a
request for a long proof — and the cheapest way is not the right one: it makes
the exercise longer without making it harder. The prompt says so, and the
generator enforces it. A premise that no line ever cites means the argument is
valid without it, so the candidate is dropped however well its proof checks out.
The checker has nothing to say about such a proof — it is perfectly sound —
which is why this is asked separately.

What the prompt describes instead is where the work actually is. Chapter 10's
own sixteen exercises are almost all single-premise, and the long ones are long
because of what they prove: Exercises 10.11 to 10.14, where ¬∀ and ¬∃ trade
places, need Negation Introduction on two implications that share an antecedent,
each of them a subproof of its own, and nesting that inside a Universal
Introduction is what a hard exercise looks like. Chapter 5 is the same story
with reductio — its hard seed questions run to 20–26 lines on a single premise.

**An exercise may have no premises at all.** Proving a law outright — `⊢
∀x.(p(x) ⇒ p(x))`, `⊢ ∀x.p(x) ⇒ ∃x.p(x)`, or Chapter 5's `⊢ ((p ⇒ q) ∧ (q ⇒ r))
⇒ (p ⇒ r)` — is entirely subproof work, and is often the longest kind. Both
prompts say so, and nothing in the pipeline requires a premise.

Reductio proofs are long in this system — there is no `false` rule, so every
contradiction routes through Negation Introduction on two implications — which
is why several natural-looking problems come out `hard`.

`seed_questions.py` loads the starter questions that ship as JSON — Chapter 5
from the five hand-written ones in `seed_questions.json`, Chapter 10 from
`ch10_questions.json`, Chapter 15 from `ch15_questions.json` — checking every
proof with that chapter's own checker first. Chapter 15's rules live only in
`static/fitch.js`, so its proofs are checked by `ch15_check.js`, which runs that
file under Node. It is safe to re-run: a question's document id is a fingerprint of its
premises and goal, so a second run updates the same documents rather than
adding more.

```bash
export OPENAI_API_KEY=...
python3 fitch_generator.py -n 3 -d medium --proofs   # CLI, prints only
python3 Tools/seed_questions.py --dry-run                  # verify the seed data
python3 Tools/seed_questions.py --chapter 10               # load Chapter 10
python3 Tools/seed_questions.py --chapter 15               # load Chapter 15 (needs node)
python3 Tools/seed_questions.py --chapter all              # load all three
```

## Chapter 10: relational exercises

The same pipeline, one chapter further on. `Introduction to Logic - Chapter 10.html`
covers Fitch proofs for Relational Logic: the eleven propositional rules plus
Universal Elimination, Universal Introduction, Existential Introduction,
Existential Elimination, and Domain Closure. It is uploaded to its own vector
store, and `ch10_generator.py` writes exercises phrased like the chapter's own
Exercise 10.x list.

`ch10_checker.py` is the counterpart to `fitch_checker.py` for that language. It
parses relation constants applied to terms and the two quantifiers — binding as
tightly as `¬`, so `∀x.p(x) ∧ ∀x.q(x)` is a conjunction of two quantified
sentences, exactly as the chapter writes it — and applies all eighteen rules
with the restrictions the chapter places on them: the substituted term must be
ground for Universal Elimination and Existential Introduction, the generalized
placeholder must be arbitrary for Universal Introduction (never a name from a
premise or from an assumption still open), Existential Elimination needs both
`∃ν.φ` and `∀ν.(φ ⇒ ψ)` with `ν` not free in `ψ`, and Domain Closure needs every
instance over a declared finite language.

Relational Logic has no truth table, so there is no validity pre-check here as
there is for Chapter 5. None is needed: Fitch is sound, so a proof whose every
line passes the checker is a proof, and the entailment it claims holds. What the
checker cannot do is rescue a bad proof of a true claim — those are dropped.

Candidates are also dropped when they are a chapter exercise in disguise. The
comparison is on the shape of the argument, blind to the names it uses and to
transposed relation arguments, so "Given ∃x.∀y.r(x,y), prove ∀y.∃x.r(x,y)" is
recognized as Exercise 10.10 rewritten.

```bash
python3 Tools/openai_vector_store.py "Tools/Introduction to Logic - Chapter 10.html"
# Chapters 12 and 13 share one store:
python3 Tools/openai_vector_store.py "Tools/Introduction to Logic - Chapter 12.html" --name "Introduction to Logic - Chapters 12-13"
python3 Tools/openai_vector_store.py "Tools/Introduction to Logic - Chapter 13.html" --store vs_6abfa15d0bf481919398f91c55d28dc7
python3 Tools/openai_vector_store.py "Tools/Introduction to Logic - Chapter 15.html"
python3 ch10_generator.py -n 4 --difficulty easy -o ch10_questions.json
python3 ch10_generator.py -n 3 --difficulty medium -o ch10_questions.json -a
```

`--append` adds to an existing file without repeating what is already in it.

**Which model matters more than anything else here.** Long relational proofs
were where `gpt-4.1` fell down: asked for one hard exercise it wrote three
candidates, failed all three, spent twelve repair calls and kept nothing —
fifteen API calls for no question. `gpt-6-astra`, on the same prompt, verified
all three on the first try in a single call, and the one it was asked for came
out at 28 lines and depth 3 on two premises: long because of the subproof work,
not because it had been padded. It is the default for both chapters. `--model`,
or the `FITCH_MODEL` environment variable, overrides it.

A medium or hard run can still come back with fewer questions than were asked
for; the page says so when it does.

Chapter 10 is reached from the same `/generate` page by picking it in the
chapter selector. Two things differ from Chapter 5 once a question is on screen:

- An exercise that fixes its language names its object constants, and the card
  and the Fitch tool both print them, since Domain Closure means nothing
  without them.
- That list of constants is handed to the Fitch tool as its language, so
  a proof answered by **Domain Closure** can be worked through there like any
  other.

Where Chapter 5 repeats itself, `fitch_generator` catches it inside a single
call. Chapter 10 draws on a much smaller stock of arguments, so the route hands
its generator everything already on file for that chapter — what is public,
what is waiting in the pool, and what this request has just claimed out of it —
and the prompt asks for something else. That is why `/generate` reads the stored
questions before calling the model, but only for Chapter 10.

## Data model

```
users/{uid}                        uid is the Firebase Auth uid
    username      string, unique
    email         string, lowercased
    display_name  string
    photo_url     string or null   (set by Google sign-in)
    providers     array            ["password"] / ["google.com"]
    created_at    timestamp
    last_login    timestamp
    stats         map              solved / attempted / streak
    level_test    map              absent until the test is first opened
        status      string         pending / skipped / done
        questions   array          ids of the questions dealt
        answers     map            question id -> chosen index, once done
        earned, possible, right, total   the marking
        level       string         e.g. "Intermediate"
        placement   map            {chapter, band}: the start level earned
        started_at, taken_at       timestamps

users/{uid}/progress/{question id}
    chapter       number
    difficulty    string           the band the question belongs to
    attempts      number           how many times this user has opened it
    solved        boolean          whether its proof has ever been completed
    solved_at     timestamp        set once, on the first solve
    updated_at    timestamp

usernames/{username_lower}
    uid           string

questions/{fingerprint}            id is sha256(premises + goal), truncated
    statement     string           the exercise as prose
    chapter       number           5 (propositional) or 10 (relational)
    premises      array of string
    goal          string
    constants     array of string  object constants the language is limited to;
                                   empty unless the exercise declares them
    hint          string
    proof         array of map     the worked answer, one map per line
    line_count    number           len(proof)
    difficulty    string           easy / medium / hard, derived from line_count
    source        string           "generated" or "seed"
    created_by    string or null   uid of whoever generated it
    created_at    timestamp

question_pool/{fingerprint}        the waiting area; same fields, no `source`

contact_messages/{auto id}         what the landing page's contact form sends
    name, email, message  string
    uid           string or null   set when the sender was signed in
    created_at    timestamp

level_test_questions/{slug}        the level test's bank, multiple choice
    topic         string           e.g. connectives, quantifier-rules
    chapter       number
    difficulty    string           easy / medium / hard
    prompt        string
    choices       array of string
    answer        number           index into choices
    explanation   string           shown in the review after submitting
    active        boolean          false keeps it out of every test
```

One progress document per question a user has met, under the profile. That is
what makes a level count *distinct* questions rather than proofs: re-solving an
exercise updates its one document and the count stays put. `attempts` counts
openings rather than wrong moves — the editor checks every line as it is
written and there is no "submit" to fail — so it is a rough denominator for the
planned accuracy gate, not an exact one. Deleting a profile clears the
subcollection too, since Firestore does not delete what is under a document.

A proof line is `{formula, rule, depth, refs, subref}`: `rule` is a rule id —
one of the eleven propositional ones, or one of Chapter 10's five quantifier
rules — `depth` is the subproof nesting level, `refs` are 1-based line numbers,
and `subref` is `[assumption line, consequent line]` for Implication
Introduction.

Because the document id is a fingerprint, generating the same exercise twice
updates one document rather than accumulating duplicates. Chapter 5 fingerprints
are the bare digest they have always been, so documents written before chapters
existed keep their ids and the links into them still work; Chapter 10 mixes the
number into the digest, which is what stops a relational exercise from ever
colliding with a propositional one. A document with no `chapter` field is read
as Chapter 5.

Firestore has no unique constraints, so the username is the document id in
`usernames` and is reserved in the *same transaction* that writes the profile.
If a handle collides, the next free variant (`name2`, `name3`, …) is used — so
a Google sign-in never fails just because someone already took that name.

Google sign-in has no username field, so one is derived from the email or
display name and made unique the same way.

## Firebase console settings this relies on

All of these are already enabled on `ilo-fellowship`:

- **Authentication → Sign-in method**: Email/Password, Google
- **Authentication → Authorized domains**: includes `localhost`
- **Firestore**: `(default)` database, native mode
- **Web app** registered (its public config lives in `firebase_web_config.json`)

Before deploying, add your production domain to the authorized domains list.

## Security notes

- `serviceAccountKey.json` is full admin access to the project. It is in
  `.gitignore` — keep it there, and never ship it to the browser.
- `firebase_web_config.json` is **public by design**. It identifies the project
  and grants nothing on its own; access is controlled by Auth and by rules.
- `firestore.rules` denies all direct client access, since the browser only
  talks to Firebase Auth and the backend does all Firestore work through the
  Admin SDK. Deploy it with:

  ```bash
  firebase deploy --only firestore:rules
  ```

- Set `ILO_SECRET_KEY` in production (it signs flash-message cookies):

  ```bash
  ILO_SECRET_KEY=$(python3 -c "import secrets;print(secrets.token_hex(32))") python3 app.py
  ```

## Environment variables

| Variable | Purpose |
|---|---|
| `FIREBASE_CREDENTIALS` | Path to the service-account JSON (default: `./serviceAccountKey.json`) |
| `FIREBASE_CREDENTIALS_JSON` | The JSON itself, for hosts that only offer env vars |
| `FIREBASE_PROJECT_ID` | Overrides the project id in the credentials |
| `FIRESTORE_EMULATOR_HOST` | e.g. `localhost:8080`, to use the local emulator |
| `ILO_SECRET_KEY` | Flask session signing key |
| `ADMIN_EMAILS` | Comma-separated emails that are admins when Firebase has verified them (see [Admins and users](#admins-and-users)) |
| `OPENAI_API_KEY` | Required by `/generate`; without it the page still lists saved questions. May live in a gitignored `.env`, which `load_env.py` reads |
| `FITCH_VECTOR_STORE_ID` | Vector store holding the chapter (has a default) |
| `FITCH_MODEL` | Defaults to `gpt-6-astra`; both generators read it |
| `CH10_VECTOR_STORE_ID` | Vector store holding Chapter 10 (has a default) |
| `CH12_13_VECTOR_STORE_ID` | Vector store holding Chapters 12 and 13, `vs_6abfa15d0bf481919398f91c55d28dc7`; no generator reads it yet |
| `CH15_VECTOR_STORE_ID` | Vector store holding Chapter 15, `vs_6abfa643a7988191b6ebaf99ed160697`; no generator reads it yet |
| `ILO_CONTACT_EMAIL` | Shown in the landing page's Contact section; omitted when unset |
| `ILO_COMMUNITY_URL` | A community link (Discord, forum…) shown beside it; omitted when unset |
| `PORT` | Defaults to 5001 (macOS uses 5000 for AirPlay) |

## Tests

```bash
python3 Tools/test_app.py
```

Runs end to end against the real Firebase project: it signs up and signs in
through the same REST endpoints the JS SDK uses, exchanges tokens for session
cookies, checks the Firestore writes, and deletes the test users afterwards.

The proof checker has no external dependencies, so it can be exercised on its
own:

```bash
python3 Tools/seed_questions.py --chapter all --dry-run
python3 Tools/test_ch10_checker.py
python3 Tools/test_progress.py
python3 Tools/test_level_test.py
```

The browser editor has its own suite, which needs a browser rather than Python:
start the app and open `/static/fitch_tests.html`.

`test_ch10_checker.py` runs offline, with no key and no network. It verifies the
proofs Chapter 10 works through in its own text and refuses the unsound
patterns the chapter warns against.

`test_level_test.py` runs offline as well. It checks dealing (the mix, topic
spread, inactive questions never dealt), marking, placing, the ladder from a
start level, and that the shipped bank can deal a full test.

`test_progress.py` runs offline too. `progress.py` is pure, so the whole gating
rule — what a new account can reach, what each solve opens, what a hand-typed
URL cannot — is checked against hand-written counts.

## Look and feel

The site wears the ILO's own colours on a white background, and
`static/style.css` gives each one a single job so a new page never has to guess
which to reach for:

| Token | Colour | Used for |
|---|---|---|
| `--red` | `#a4161a` | Identity only — the nav bar, page headings, every third card, the `hard` band |
| `--orange` / `--orange-deep` | `#ed7a1b` / `#b45309` | Highlight and the secondary call to action — the nav's sign-up button, the eyebrow, every third card, the loaded-question edge, the `medium` band |
| `--blue` | `#297197` | The primary action and every affordance — primary buttons, links, focus rings, scope bars, selected lines, filter chips, the `easy` band |

The three are kept deliberately apart, and the split matters in two places:

- **Red is identity, not action.** Primary buttons are blue. Red on a button
  plus red in the bar plus red headings makes a page that is only red.
- **Orange sits at hue 26°, red at 358°.** An earlier coral at hue 10° was close
  enough to red that the two read as one colour, which is also why the `medium`
  and `hard` badges were hard to tell apart. The bright orange fills shapes; the
  deep one is used wherever orange is text or sits behind white text.

The difficulty badges are filled tints rather than outlines — at that size a pill
of colour separates the three bands far better than a hairline and a word.

The dashboard's level cards borrow the same three, in the same order: blue for
easy, orange for medium, red for hard, on the top edge and in the progress bar.
A locked card keeps its layout and loses its colour, so it reads as something
waiting rather than something broken, and a cleared one turns the success teal.

Every page carries all three. The bar keeps ordinary links — colour arrives on
hover, as an underline in each link's own accent, lightened because the body's
orange and blue are too dark to register against the red. The link for the page
you are on keeps that underline, so the bar also says where you are. The main block on a
page (the auth card, the proof board) is topped with a three-colour stripe, and
card rows cycle blue → red → orange, the way the ILO home page tints its three
day-cards.

Red doubles as the error colour, so alerts are drawn as a tinted block with dark
red text rather than as brand-red type, which keeps the two readings apart.
Success keeps a teal (`#0e8a6f`), the colour of the ILO site's own Register
button.

Every text-on-background pair clears WCAG AA (4.5:1) — badges, chips and the
links inside cards included.

## Files

| File | Role |
|---|---|
| `app.py` | Routes, session cookies, auth API |
| `firestore_db.py` | Firestore data layer and Admin SDK setup |
| `progress.py` | The level ladder — which chapters and bands are unlocked |
| `level_test.py` | The sign-up level test — dealing, marking, and the start level it earns |
| `Tools/level_test_questions.json` | The level test's multiple-choice bank |
| `fitch_checker.py` | Server-side proof checker, mirroring `static/fitch.js` |
| `fitch_generator.py` | Writes exercises with the GPT API and verifies them |
| `ch10_checker.py` | Proof checker for the relational system of Chapter 10 |
| `ch10_generator.py` | Writes Chapter 10 exercises and verifies them |
| `Tools/openai_vector_store.py` | Uploads a chapter and indexes it for `file_search`, as UTF-8 even when the file is saved as Windows-1252 |
| `load_env.py` | Reads `.env` into the environment, without a dependency |
| `Tools/seed_questions.py` | Loads each chapter's starter questions into Firestore |
| `seed_questions.json` | The five hand-written Chapter 5 starters and their proofs |
| `ch10_questions.json` | The Chapter 10 starters, written by `ch10_generator.py` |
| `Tools/ch15_questions.json` | The Chapter 15 induction and equality starters and their proofs |
| `Tools/ch15_check.js` | Checks the Chapter 15 proofs with `static/fitch.js`, under Node |
| `static/fitch_tests.html` | Browser tests for the editor; open `/static/fitch_tests.html` |
| `static/style.css` | The whole stylesheet; the palette is the `:root` block at the top |
| `static/generate.js` | The Generate page |
| `static/auth.js` | Firebase Auth in the browser (ES module) |
| `static/main.js` | Password strength, username availability, show/hide |
| `static/landing.js` | The landing page's contact form |
| `static/level_test.js` | The level test page: one question at a time, then the result |
| `templates/` | Jinja templates |
| `firebase_web_config.json` | Public web app config |
| `firestore.rules` | Locks Firestore to Admin SDK access only |
| `Tools/test_app.py` | End-to-end tests |
| `Tools/test_ch10_checker.py` | Offline tests for the Chapter 10 checker |
| `Tools/test_progress.py` | Offline tests for the level ladder |
| `Tools/test_level_test.py` | Offline tests for the level test |
| `Tools/test_admin.py` | Offline tests for admin roles |
| `Tools/create_account.py`, `Tools/set_role.py` | Admin scripts: make accounts, change roles |
| `Tools/Introduction to Logic - Chapter *.html` | The textbook chapters the generators' vector stores are built from |
| `Tools/_root.py` | Lets the scripts in `Tools/` import the app's modules from the root |
