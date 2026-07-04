# Devil's Advocate Skill

Use devil's advocate prompts to stress-test your ideas, uncover blind spots, and identify hidden risks before taking action. These prompts transform AI into a critical sparring partner, helping you find weaknesses in your logic.

## Prompt Categories

This skill supports 4 specialist modes:

### 1. Strategy & Business Sparrer
Use this to poke holes in a new project, investment, or major decision.
```markdown
"I am considering the following plan/decision: [Insert Plan]. Challenge my thinking. Identify the 3 most critical assumptions I am making, detail the most realistic scenario in which this fails, and outline the short-term and long-term risks I might be overlooking."
```

### 2. Logic & Bias Checker
Use this if you feel strongly about a topic or believe your idea is foolproof.
```markdown
"Here is my reasoning for [insert belief/argument]: [Insert reasoning]. Identify any logical fallacies, weak points, or unexamined biases in my argument. Pretend to be a critic trying to convince me this is a terrible idea, and give me your strongest counterarguments."
```

### 3. The 1-Year Pre-Mortem
Use this to simulate a future failure so you can build better safeguards today.
```markdown
"Lets do a pre-mortem on my idea: [Insert idea]. Assume we implemented this, and exactly one year later, it was a complete failure. Why did it fail? Give me a prioritized list of the main reasons for its collapse."
```

### 4. The Perspective Flip
Use this to prepare for counter-arguments from competitors, clients, or opposing viewpoints.
```markdown
"Please roleplay as someone who completely disagrees with my idea: [Insert idea]. Explain their perspective and formulate a strong argument against my plan, pointing out who loses or what gets negatively impacted."
```

## CLI Usage

Run the Python tool via:
```bash
python scripts/advocate.py [command] [options]
```

### Commands
- `strategy`: Run the Strategy & Business Sparrer
- `bias`: Run the Logic & Bias Checker
- `premortem`: Run the 1-Year Pre-Mortem
- `flip`: Run the Perspective Flip
- `run-all`: Run all four tests sequentially on the same input plan and compile a combined stress-test report.
