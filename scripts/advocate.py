#!/usr/bin/env python3
import os
import sys
import json
import argparse
from pathlib import Path
from datetime import datetime

# Try to import rich for enhanced UI, fallback to standard print if not installed
try:
    from rich.console import Console
    from rich.markdown import Markdown
    from rich.panel import Panel
    from rich.status import Status
    from rich.table import Table
    from rich.prompt import Prompt, Confirm
    HAS_RICH = True
except ImportError:
    HAS_RICH = False

# Fallback print functions if rich is missing
def print_info(msg):
    if HAS_RICH:
        Console().print(f"[blue][info][/blue] {msg}")
    else:
        print(f"[*] {msg}")

def print_error(msg):
    if HAS_RICH:
        Console().print(f"[bold red]Error:[/bold red] {msg}", err=True)
    else:
        print(f"Error: {msg}", file=sys.stderr)

def print_success(msg):
    if HAS_RICH:
        Console().print(f"[bold green]Success:[/bold green] {msg}")
    else:
        print(f"[+] {msg}")

# Configuration management
CONFIG_DIR = Path.home() / ".config" / "devils-advocate"
CONFIG_FILE = CONFIG_DIR / "config.json"

DEFAULT_GEMINI_MODEL = "gemini-1.5-pro"
DEFAULT_ANTHROPIC_MODEL = "claude-3-5-sonnet-20241022"

def load_config():
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print_error(f"Failed to read config file: {e}")
    return {}

def save_config(config):
    try:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        # On Unix, restrict permissions
        if os.name != 'nt':
            CONFIG_DIR.chmod(0o700)
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=4)
        if os.name != 'nt':
            CONFIG_FILE.chmod(0o600)
        print_success(f"Configuration saved to {CONFIG_FILE}")
    except Exception as e:
        print_error(f"Failed to save config: {e}")

def run_setup_wizard():
    config = load_config()
    
    print_info("--- Devil's Advocate Setup Wizard ---")
    
    current_gemini = config.get("gemini_api_key", os.environ.get("GEMINI_API_KEY", ""))
    current_anthropic = config.get("anthropic_api_key", os.environ.get("ANTHROPIC_API_KEY", ""))
    
    # Mask API keys for display
    def mask(key):
        return f"{key[:8]}...{key[-8:]}" if len(key) > 16 else "(not set)"

    if HAS_RICH:
        console = Console()
        console.print(f"Current Gemini API Key: [yellow]{mask(current_gemini)}[/yellow]")
        console.print(f"Current Anthropic API Key: [yellow]{mask(current_anthropic)}[/yellow]")
        
        gemini_key = Prompt.ask("Enter Gemini API Key (leave blank to keep current)", default="", show_default=False)
        anthropic_key = Prompt.ask("Enter Anthropic API Key (leave blank to keep current)", default="", show_default=False)
        
        if gemini_key:
            config["gemini_api_key"] = gemini_key
        if anthropic_key:
            config["anthropic_api_key"] = anthropic_key
            
        providers = []
        if config.get("gemini_api_key") or os.environ.get("GEMINI_API_KEY"):
            providers.append("gemini")
        if config.get("anthropic_api_key") or os.environ.get("ANTHROPIC_API_KEY"):
            providers.append("anthropic")
            
        if providers:
            default_p = Prompt.ask("Choose default provider", choices=providers, default=config.get("default_provider", providers[0]))
            config["default_provider"] = default_p
        else:
            console.print("[warning]No API keys configured yet. You will need to pass them via environment variables or run setup later.[/warning]")
    else:
        print(f"Current Gemini API Key: {mask(current_gemini)}")
        print(f"Current Anthropic API Key: {mask(current_anthropic)}")
        gemini_key = input("Enter Gemini API Key (leave blank to keep current): ").strip()
        anthropic_key = input("Enter Anthropic API Key (leave blank to keep current): ").strip()
        
        if gemini_key:
            config["gemini_api_key"] = gemini_key
        if anthropic_key:
            config["anthropic_api_key"] = anthropic_key
            
        providers = []
        if config.get("gemini_api_key") or os.environ.get("GEMINI_API_KEY"):
            providers.append("gemini")
        if config.get("anthropic_api_key") or os.environ.get("ANTHROPIC_API_KEY"):
            providers.append("anthropic")
            
        if providers:
            default_p = input(f"Choose default provider ({'/'.join(providers)}) [{config.get('default_provider', providers[0])}]: ").strip()
            config["default_provider"] = default_p if default_p in providers else config.get("default_provider", providers[0])
            
    save_config(config)

def get_api_key(provider):
    # Check env var first, then config
    env_var_name = "GEMINI_API_KEY" if provider == "gemini" else "ANTHROPIC_API_KEY"
    key = os.environ.get(env_var_name)
    if key:
        return key
    
    config = load_config()
    return config.get(f"{provider}_api_key")

# LLM integration helpers
def call_gemini(api_key, model_name, system_prompt, prompt):
    try:
        import google.generativeai as genai
    except ImportError:
        raise ImportError("google-generativeai library is not installed. Run 'pip install google-generativeai'")
        
    genai.configure(api_key=api_key)
    
    # Configure generation
    generation_config = {
        "temperature": 0.4,
        "top_p": 0.95,
        "max_output_tokens": 4096,
    }
    
    # Create the model
    model = genai.GenerativeModel(
        model_name=model_name or DEFAULT_GEMINI_MODEL,
        generation_config=generation_config,
        system_instruction=system_prompt
    )
    
    response = model.generate_content(prompt)
    return response.text

def call_anthropic(api_key, model_name, system_prompt, prompt):
    try:
        import anthropic
    except ImportError:
        raise ImportError("anthropic library is not installed. Run 'pip install anthropic'")
        
    client = anthropic.Anthropic(api_key=api_key)
    
    response = client.messages.create(
        model=model_name or DEFAULT_ANTHROPIC_MODEL,
        max_tokens=4096,
        temperature=0.4,
        system=system_prompt,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )
    # Handle single text content block output
    if isinstance(response.content, list):
        return response.content[0].text
    return response.content

def run_stress_test(provider, model_name, system_prompt, prompt):
    api_key = get_api_key(provider)
    if not api_key:
        raise ValueError(f"API Key for {provider} not found. Please run setup via 'python scripts/advocate.py setup' or set environment variable.")
        
    if provider == "gemini":
        return call_gemini(api_key, model_name, system_prompt, prompt)
    elif provider == "anthropic":
        return call_anthropic(api_key, model_name, system_prompt, prompt)
    else:
        raise ValueError(f"Unsupported provider: {provider}")

# Prompts setup
SYSTEM_PROMPT = """You are a highly analytical, constructive, and rigorous Devil's Advocate.
Your goal is to stress-test ideas, arguments, decisions, and strategies.
Be direct, objective, and intellectually honest.
Avoid empty compliments or validating the user's plan just to be polite.
Focus on finding fatal flaws, hidden assumptions, overlooked risks, logical biases, and negative perspectives.
Provide structured, actionable advice with clear headings, lists, and markdown formatting.
Always include:
1. An executive summary/verdict of structural risk.
2. The core analysis requested.
3. Mitigation strategies (how to build safeguards or fix logic gaps).
4. Falsifiability markers (e.g. "If X happens, this plan has failed. To monitor this, look at metrics Y.")"""

PROMPTS = {
    "strategy": """I am considering the following plan/decision:
{input_text}

Challenge my thinking.
Identify the 3 most critical assumptions I am making.
Detail the most realistic scenario in which this fails.
Outline the short-term and long-term risks I might be overlooking.""",

    "bias": """Here is my reasoning for:
{input_text}

Identify any logical fallacies, weak points, or unexamined biases in my argument.
Pretend to be a critic trying to convince me this is a terrible idea, and give me your strongest counterarguments.""",

    "premortem": """Let's do a pre-mortem on my idea:
{input_text}

Assume we implemented this, and exactly one year later, it was a complete failure. Why did it fail?
Give me a prioritized list of the main reasons for its collapse.""",

    "flip": """Please roleplay as someone who completely disagrees with my idea:
{input_text}

Explain their perspective and formulate a strong argument against my plan, pointing out who loses or what gets negatively impacted."""
}

def get_input(args_input):
    if args_input:
        if Path(args_input).exists():
            with open(args_input, "r", encoding="utf-8") as f:
                return f.read().strip()
        return args_input
    
    # Prompt the user interactively
    print_info("Enter your plan, reasoning, or idea below (Ctrl+D/Ctrl+Z then Enter to finish on a new line):")
    lines = []
    try:
        while True:
            line = input()
            lines.append(line)
    except EOFError:
        pass
    return "\n".join(lines).strip()

def main():
    parser = argparse.ArgumentParser(description="Devil's Advocate CLI - Stress-test your decisions, arguments, and plans.")
    subparsers = parser.add_subparsers(dest="command", help="Subcommand to execute")
    
    # Setup subcommand
    subparsers.add_parser("setup", help="Configure API keys and defaults")
    
    # Common argument parser for other commands
    common_parser = argparse.ArgumentParser(add_help=False)
    common_parser.add_argument("input", nargs="?", help="The idea/plan text to analyze, or a path to a file containing it")
    common_parser.add_argument("--provider", choices=["gemini", "anthropic"], help="Override default LLM provider")
    common_parser.add_argument("--model", help="Override default LLM model name")
    common_parser.add_argument("--output", "-o", help="Custom filepath to save the markdown report (defaults to reports/)")
    
    # Subcommands mapping to prompts
    subparsers.add_parser("strategy", parents=[common_parser], help="Run Strategy & Business Sparrer")
    subparsers.add_parser("bias", parents=[common_parser], help="Run Logic & Bias Checker")
    subparsers.add_parser("premortem", parents=[common_parser], help="Run 1-Year Pre-Mortem simulation")
    subparsers.add_parser("flip", parents=[common_parser], help="Run Perspective Flip roleplay")
    subparsers.add_parser("run-all", parents=[common_parser], help="Run all 4 stress tests sequentially and save a compiled report")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
        
    if args.command == "setup":
        run_setup_wizard()
        sys.exit(0)
        
    # Resolve provider and keys
    config = load_config()
    provider = args.provider or config.get("default_provider")
    
    if not provider:
        # Auto-detect provider based on keys
        gemini_key = get_api_key("gemini")
        anthropic_key = get_api_key("anthropic")
        if gemini_key:
            provider = "gemini"
        elif anthropic_key:
            provider = "anthropic"
        else:
            print_error("No provider or API keys configured. Run 'python scripts/advocate.py setup' first.")
            sys.exit(1)
            
    model_name = args.model
    if not model_name:
        model_name = DEFAULT_GEMINI_MODEL if provider == "gemini" else DEFAULT_ANTHROPIC_MODEL
        
    # Get input content
    input_text = get_input(args.input)
    if not input_text:
        print_error("No input text provided. Please provide an inline text, a path to a text file, or feed it into standard input.")
        sys.exit(1)
        
    # Create output directory
    reports_dir = Path("reports")
    reports_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    try:
        if args.command == "run-all":
            print_info(f"Running all 4 stress tests via {provider} ({model_name})...")
            
            responses = {}
            for test_name, prompt_template in PROMPTS.items():
                prompt = prompt_template.format(input_text=input_text)
                
                # Show loading indicator
                status_text = f"Generating {test_name.capitalize()} report..."
                if HAS_RICH:
                    with Status(status_text, spinner="dots"):
                        responses[test_name] = run_stress_test(provider, model_name, SYSTEM_PROMPT, prompt)
                else:
                    print(f"[*] {status_text}")
                    responses[test_name] = run_stress_test(provider, model_name, SYSTEM_PROMPT, prompt)
            
            # Format comprehensive report
            compiled_report = f"""# Devil's Advocate Stress-Test Suite Report

**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Provider/Model:** {provider} / {model_name}

---

## The Input Plan / Idea
```text
{input_text}
```

---

## 1. Strategy & Business Sparrer
{responses['strategy']}

---

## 2. Logic & Bias Checker
{responses['bias']}

---

## 3. The 1-Year Pre-Mortem
{responses['premortem']}

---

## 4. Perspective Flip
{responses['flip']}
"""
            # Save report
            out_file = Path(args.output) if args.output else reports_dir / f"{timestamp}_devils_advocate_compiled.md"
            with open(out_file, "w", encoding="utf-8") as f:
                f.write(compiled_report)
                
            print_success(f"Comprehensive report saved to: [cyan]{out_file}[/cyan]")
            if HAS_RICH:
                Console().print(Panel(Markdown(compiled_report[:1000] + "\n\n...(Report truncated for terminal preview. Open the file to view the full details.)"), title="Report Preview", expand=False))
            else:
                print("\nReport Preview:\n" + compiled_report[:500] + "\n...")
                
        else:
            # Single prompt run
            prompt_template = PROMPTS[args.command]
            prompt = prompt_template.format(input_text=input_text)
            
            status_text = f"Running Devil's Advocate ({args.command}) via {provider}..."
            if HAS_RICH:
                with Status(status_text, spinner="dots"):
                    response = run_stress_test(provider, model_name, SYSTEM_PROMPT, prompt)
            else:
                print(f"[*] {status_text}")
                response = run_stress_test(provider, model_name, SYSTEM_PROMPT, prompt)
                
            # Format report
            report = f"""# Devil's Advocate Analysis: {args.command.upper()}

**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Provider/Model:** {provider} / {model_name}

## Input Plan/Reasoning
```text
{input_text}
```

---

## Analysis & Critique
{response}
"""
            # Save report
            out_file = Path(args.output) if args.output else reports_dir / f"{timestamp}_{args.command}.md"
            with open(out_file, "w", encoding="utf-8") as f:
                f.write(report)
                
            print_success(f"Report saved to: {out_file}")
            if HAS_RICH:
                Console().print(Panel(Markdown(response), title=f"Devil's Advocate: {args.command.capitalize()}", expand=False))
            else:
                print("\n" + response)
                
    except Exception as e:
        print_error(f"Execution failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
