# Research note: studying AI Use Navigator at a university

This note outlines how the prototype could be studied and published as part of a university's LLM project.

## Research questions

**RQ1.** How closely do LLM-proposed traffic-light colours agree with the colours teachers assign to their own assignments?

**RQ2.** Do instructions revised after a persona review lead to fewer clarification questions from students than the original instructions?

**RQ3.** When students can check an intended AI use before acting, does the share of correctly reported AI use in submitted work change?

## Study design

**Study 1: agreement (RQ1).** Collect about 100 real assignments from several degree programmes, with the colour each teacher set for each sub-task. Run the app on each one. Report agreement with Cohen's kappa per colour, list the disagreements, and interview a sample of teachers about the cases where they disagree with the app. Repeated runs give a measure of how stable the model's answers are.

**Study 2: persona review (RQ2).** In a set of courses, randomly assign the AI-use instructions to an original or a persona-revised version. Count the clarification questions students send in Moodle and by email during the first two weeks, and run a short comprehension check ("Which of these uses are allowed?").

**Study 3: student check (RQ3).** Offer the student view in a few courses and compare the completeness of AI-use declarations with matched courses that do not use it.

## Measures

- Agreement: Cohen's kappa, confusion matrix, per-colour recall.
- Stability: share of cases with the same colour in all repeated runs.
- Clarity: clarification questions per student, comprehension-check score.
- Disclosure quality: share of declarations that name the tool, purpose and parts of the work.

## Ethics and data

Assignments are course material, not personal data, but student messages and declarations are. Studies 2 and 3 need consent and pseudonymised data. The privacy filter already removes common identifiers before any text reaches the model.

## Fit with prior work

The persona review applies earlier work on interviewing AI-generated personas (Azem et al., FLLM 2025) and on generative AI in persona development (CHI 2026 systematic review) to a new use: testing policy instructions before students read them.
