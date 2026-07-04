# Devil's Advocate: Cognitive Sparring Partner for Claude Code & Gemini

**Devil's Advocate is an open-source stress-testing tool and skill for Claude Code and Gemini CLI.** It helps you poke holes in strategies, verify logical fallacies/biases, perform 1-year pre-mortems, and explore opposing perspectives. Every analysis generates a structured, actionable markdown report with prioritized warnings, critical assumptions, failure modes, and falsifiable leading indicators.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python Version](https://img.shields.io/badge/Python-3.10+-blue.svg)](requirements.txt)
[![Claude Code Skill](https://img.shields.io/badge/Claude%20Code-Skill-blue.svg)](skills/advocate/SKILL.md)

---

## Why Devil's Advocate?

*   **Stress-test decisions before they cost money or time.** Turn AI into an intellectually honest critic rather than an agreeable assistant.
*   **Structured risk analysis.** No vague critiques; every report details critical assumptions, failure triggers, and mitigation paths.
*   **Falsifiability-focused.** Every recommendation includes a metric or check: *"How would we know this recommendation failed, and what should we monitor to catch it early?"*
*   **Dual LLM support.** Connects to Google Gemini API (default: `gemini-1.5-pro`) and Anthropic API (default: `claude-3-5-sonnet-20241022`).

---

## Installation

### 1. Clone the repository
```bash
git clone https://github.com/your-username/devils-advocate.git
cd devils-advocate
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the interactive setup wizard
Configure your Gemini or Anthropic API keys:
```bash
python scripts/advocate.py setup
```

---

## Quick Start

### Run a Strategy & Business Sparring session:
Identify critical assumptions and failure paths for a new business decision:
```bash
python scripts/advocate.py strategy "We are going to launch a premium subscription tier for our developer tools priced at $49/mo, assuming we can convert 3% of our free tier base."
```

### Check Logic and Overcome Bias:
Challenge your logic on strongly held beliefs or arguments:
```bash
python scripts/advocate.py bias "Since our server logs show 99.9% uptime, our customers must be highly satisfied with our product performance and we don't need to prioritize UX speed optimization."
```

### Simulate a 1-Year Pre-Mortem:
Fast-forward one year and analyze why your project collapsed:
```bash
python scripts/advocate.py premortem "We are migrating our legacy database to DynamoDB over the weekend with a team of three developers."
```

### Perform a Perspective Flip:
Roleplay against a strong opponent, competitor, or critic:
```bash
python scripts/advocate.py flip "Adding a social feed to our productivity app will increase user engagement and lifetime value."
```

### Run the Full Stress-Test Suite:
Run all four analyses sequentially on your idea and produce a unified markdown report:
```bash
python scripts/advocate.py run-all "Starting a new remote-first agency specializing in custom AI automation for retail clients."
```

---

## CLI Command Map

| Command | Description | Focus Area |
|---------|-------------|------------|
| `setup` | Set API keys and default model/provider | Configurations |
| `strategy` | Challenge decisions, identify assumptions & risks | Strategy & Business |
| `bias` | Check logical fallacies, unexamined biases, and counterarguments | Logic & Arguments |
| `premortem` | Fast-forward 1 year and detail reasons for complete collapse | Future Simulation |
| `flip` | Roleplay as someone who completely disagrees with the plan | Perspective & Competition |
| `run-all` | Execute all 4 sparrers sequentially and compile a master report | Full Stress-Test |

---

## Output Architecture

Reports are written as markdown files inside the `reports/` folder with filenames like `reports/YYYYMMDD_HHMMSS_<command>.md`.

Each report matches a strict structural schema:
1.  **Executive Risk Score / Verdict**: Structural risk evaluation.
2.  **Core Critique**: Detailed stress testing.
3.  **Actionable Mitigations**: Safeguards and plan updates.
4.  **Falsifiability Indicators**: Fail-safe metrics to monitor.

---

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
