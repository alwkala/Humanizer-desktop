"""
engine/cli.py
Lean, high-performance command-line interface for HumanizerEngine.
Provides zero-dependency terminal interaction, document transformation, and metrics inspection.
"""

import sys
import os
import argparse
import time
import json
from typing import Optional

# Enable ANSI escape sequences & UTF-8 on Windows 10/11
if sys.platform == "win32":
    os.system("")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from .config import EngineConfig
from .naturalizer import HumanizerEngine
from .text_metrics import TextMetricsEngine, TextMetricsModel
from .docx_processor import EngineProgress, TransformationResult
from .slm.engine import SLMEngine

# Terminal styling constants
CLR_RESET = "\033[0m"
CLR_BOLD = "\033[1m"
CLR_CYAN = "\033[36m"
CLR_GREEN = "\033[32m"
CLR_YELLOW = "\033[33m"
CLR_RED = "\033[31m"
CLR_GRAY = "\033[90m"
CLR_WHITE = "\033[97m"


CLI_VERSION = "0.5.0"


def print_banner(quiet: bool = False):
    if quiet:
        return
    banner = f"""{CLR_CYAN}{CLR_BOLD}
  +===========================================================+
  |            HUMANIZER DESKTOP -- STANDALONE CLI            |
  |         Offline-First Neural Text Naturalization          |
  |                     Version {CLI_VERSION}                         |
  +===========================================================+{CLR_RESET}
"""
    print(banner)


def format_metrics_card(metrics: TextMetricsModel, elapsed: float, backend_name: str = "LanguageAdapter (Rule-Based)") -> str:
    verdict_color = CLR_GREEN if metrics.verdict in ["PASS", "human"] else (CLR_YELLOW if metrics.verdict == "ADJUST" else CLR_RED)
    ai_prob_pct = metrics.ai_detector_score * 100

    card = f"""
  {CLR_BOLD}--- TRANSFORMATION METRICS SUMMARY ------------------------{CLR_RESET}
  {CLR_WHITE}Engine Backend:{CLR_RESET}       {CLR_CYAN}{backend_name}{CLR_RESET}
  {CLR_WHITE}Word Count:{CLR_RESET}           {metrics.word_count:>6} words
  {CLR_WHITE}Sentence Count:{CLR_RESET}       {metrics.sentence_count:>6} sentences
  {CLR_WHITE}Burstiness Score:{CLR_RESET}     {metrics.burstiness_score:>6.2f}  {CLR_GRAY}(target: >= 0.45){CLR_RESET}
  {CLR_WHITE}Lexical Diversity:{CLR_RESET}    {metrics.lexical_diversity_ttr:>6.2f}  {CLR_GRAY}(TTR ratio){CLR_RESET}
  {CLR_WHITE}AI Probability:{CLR_RESET}       {metrics.ai_detector_score*100:>5.1f}%
  {CLR_WHITE}Detection Verdict:{CLR_RESET}    {verdict_color}{CLR_BOLD}{metrics.ai_detector_verdict.upper()}{CLR_RESET} ({verdict_color}{metrics.verdict}{CLR_RESET})
  {CLR_WHITE}AI Slop Clean:{CLR_RESET}        {CLR_GREEN if metrics.is_ai_slop_clean else CLR_YELLOW}{'YES (0 slop terms)' if metrics.is_ai_slop_clean else f'NO ({len(metrics.detected_ai_slop_terms)} terms)'}{CLR_RESET}
  {CLR_WHITE}Processing Time:{CLR_RESET}      {elapsed:>6.2f}s
  {CLR_BOLD}-----------------------------------------------------------{CLR_RESET}
"""
    if not metrics.is_ai_slop_clean and metrics.detected_ai_slop_terms:
        card += f"  {CLR_YELLOW}Slop Detected:{CLR_RESET} {', '.join(metrics.detected_ai_slop_terms)}\n"

    if metrics.calibration_notes:
        card += f"  {CLR_GRAY}Quality Notes:{CLR_RESET}\n"
        for note in metrics.calibration_notes:
            card += f"    * {note}\n"

    return card


def build_config_from_args(args) -> EngineConfig:
    preset_name = (args.preset or "universal").lower()
    if preset_name == "academic":
        cfg = EngineConfig.academic()
    elif preset_name == "business":
        cfg = EngineConfig.business()
    elif preset_name == "marketing":
        cfg = EngineConfig.marketing()
    elif preset_name == "conversational":
        cfg = EngineConfig.conversational()
    elif preset_name == "student":
        cfg = EngineConfig.student_simulation(tier=args.tier or "AVERAGE")
    elif preset_name == "metrics_only" or preset_name == "metrics-only":
        cfg = EngineConfig.metrics_only()
    else:
        cfg = EngineConfig.universal()

    # Apply manual overrides if explicitly requested
    if args.no_citations:
        cfg.enable_citation_masking = False
    if args.no_slop:
        cfg.enable_ai_slop_cleansing = False
    if args.no_burstiness:
        cfg.enable_burstiness_sculpting = False
    if args.flaws is not None:
        cfg.inject_human_flaws = True
        cfg.flaw_intensity = float(args.flaws)
    if getattr(args, "slm", False):
        cfg.enable_local_slm = True
        if getattr(args, "model_path", None):
            cfg.slm_model_path = args.model_path
        if getattr(args, "model_tier", None):
            cfg.slm_model_tier = args.model_tier

    return cfg


def handle_text_mode(text: str, cfg: EngineConfig, args) -> int:
    t0 = time.time()
    backend_desc = "LanguageAdapter (Rule-Based)"
    if cfg.enable_local_slm:
        slm = SLMEngine.get_instance()
        if not slm.is_available():
            from .slm import SLMConfig
            slm.load_model(SLMConfig(model_path=cfg.slm_model_path, model_tier=cfg.slm_model_tier or "auto"))

        if slm.is_available():
            info = slm.get_model_info()
            backend_desc = f"SLM Neural ({info['model_tier'].upper()})"
            if not args.quiet and not args.json:
                print(f"  {CLR_GREEN}✓ SLM Backend Active:{CLR_RESET} {info['model_tier'].upper()} ({info['model_name']})")
        else:
            backend_desc = "Rule-Based Fallback (Arabic/English Adapter)"
            if not args.quiet and not args.json:
                print(f"  {CLR_YELLOW}⚠ SLM Notice:{CLR_RESET} Neural engine unavailable (model path missing or runtime uninitialized).")
                print(f"                Operating in enhanced {CLR_CYAN}Rule-Based LanguageAdapter{CLR_RESET} mode.")

    if not args.quiet and not args.json:
        print(f"  {CLR_GRAY}Profile:{CLR_RESET} {CLR_CYAN}{args.preset.upper()}{CLR_RESET} | {CLR_GRAY}Input length:{CLR_RESET} {len(text.split())} words")

    out_text, metrics = HumanizerEngine.humanize_text_with_metrics(
        text=text,
        config=cfg
    )
    elapsed = time.time() - t0

    if args.json:
        payload = {
            "success": True,
            "backend": backend_desc,
            "transformed_text": out_text,
            "metrics": {
                "word_count": metrics.word_count,
                "sentence_count": metrics.sentence_count,
                "burstiness_score": metrics.burstiness_score,
                "lexical_diversity_ttr": metrics.lexical_diversity_ttr,
                "ai_detector_score": metrics.ai_detector_score,
                "ai_detector_verdict": metrics.ai_detector_verdict,
                "is_ai_slop_clean": metrics.is_ai_slop_clean,
                "verdict": metrics.verdict
            },
            "elapsed_seconds": round(elapsed, 3)
        }
        print(json.dumps(payload, indent=2))
        return 0

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(out_text)
        print(f"  {CLR_GREEN}✓ Successfully saved transformed text to:{CLR_RESET} {args.output}")
    else:
        print(f"\n  {CLR_BOLD}--- NATURALIZED OUTPUT ------------------------------------{CLR_RESET}\n")
        print(out_text)

    if not args.quiet:
        print(format_metrics_card(metrics, elapsed, backend_name=backend_desc))

    return 0


def handle_docx_mode(input_path: str, output_path: str, cfg: EngineConfig, args) -> int:
    t0 = time.time()
    if not os.path.exists(input_path):
        print(f"  {CLR_RED}Error: File not found:{CLR_RESET} {input_path}", file=sys.stderr)
        return 1

    if not args.quiet and not args.json:
        print(f"  {CLR_GRAY}Source File:{CLR_RESET} {CLR_WHITE}{input_path}{CLR_RESET}")
        print(f"  {CLR_GRAY}Target File:{CLR_RESET} {CLR_WHITE}{output_path}{CLR_RESET}")
        print(f"  {CLR_GRAY}Profile:{CLR_RESET}     {CLR_CYAN}{args.preset.upper()}{CLR_RESET}\n")

    def progress_callback(prog: EngineProgress):
        if args.quiet or args.json:
            return
        total = max(1, prog.total_paragraphs)
        pct = prog.percentage
        bar_len = 28
        filled = int(bar_len * (prog.paragraphs_done / total))
        bar = "█" * filled + "░" * (bar_len - filled)
        snippet = prog.current_step.strip()
        sys.stdout.write(f"\r  {CLR_CYAN}[{bar}]{CLR_RESET} {pct:3d}% | {snippet:<32}")
        sys.stdout.flush()

    result: TransformationResult = HumanizerEngine.humanize_docx(
        input_docx=input_path,
        output_docx=output_path,
        config=cfg,
        progress_callback=progress_callback
    )
    elapsed = time.time() - t0

    if not args.quiet and not args.json:
        print("\n")

    if not result.success:
        print(f"  {CLR_RED}Transformation Failed:{CLR_RESET} {result.error_message}", file=sys.stderr)
        return 1

    if args.json:
        payload = {
            "success": True,
            "input_file": input_path,
            "output_file": output_path,
            "word_count": result.word_count,
            "burstiness_score": result.burstiness_score,
            "final_ai_score": result.final_ai_score,
            "citations_preserved": result.citations_preserved,
            "elapsed_seconds": round(elapsed, 3)
        }
        print(json.dumps(payload, indent=2))
        return 0

    print(f"  {CLR_GREEN}{CLR_BOLD}✓ Document Naturalization Completed!{CLR_RESET}")
    print(f"  Transformed {result.word_count} words in {elapsed:.2f}s.")
    print(f"  Output saved safely to: {CLR_WHITE}{output_path}{CLR_RESET}")

    # Inspect final file metrics
    try:
        import docx
        doc = docx.Document(output_path)
        full_text = "\n\n".join([p.text for p in doc.paragraphs if p.text.strip()])
        metrics = TextMetricsEngine.analyze(full_text)
        if not args.quiet:
            print(format_metrics_card(metrics, elapsed))
    except Exception:
        pass

    return 0


def handle_analyze_mode(text: str, args) -> int:
    t0 = time.time()
    metrics = TextMetricsEngine.analyze(text)
    elapsed = time.time() - t0

    if args.json:
        payload = {
            "word_count": metrics.word_count,
            "sentence_count": metrics.sentence_count,
            "burstiness_score": metrics.burstiness_score,
            "lexical_diversity_ttr": metrics.lexical_diversity_ttr,
            "ai_detector_score": metrics.ai_detector_score,
            "ai_detector_verdict": metrics.ai_detector_verdict,
            "is_ai_slop_clean": metrics.is_ai_slop_clean,
            "detected_ai_slop_terms": metrics.detected_ai_slop_terms,
            "elapsed_seconds": round(elapsed, 3)
        }
        print(json.dumps(payload, indent=2))
        return 0

    print(f"  {CLR_BOLD}--- TEXT METRICS AUDIT (READ ONLY) ------------------------{CLR_RESET}")
    print(format_metrics_card(metrics, elapsed))
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="humanizer",
        description="Humanizer Desktop — Offline-First Text Naturalization & Detection Bypass Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Examples:
  # Naturalize a text string
  python cli.py -t "In today's fast-paced world, we must delve into systems."

  # Naturalize a Word document (.docx)
  python cli.py document.docx -o naturalized.docx --preset academic

  # Analyze metrics without altering text
  python cli.py -a "Text to inspect for AI slop and burstiness"

  # Pipe text through stdin
  cat essay.txt | python cli.py --stdin --preset conversational
"""
    )

    parser.add_argument("file", nargs="?", default=None, help="Input document path (.docx, .txt, .md)")
    parser.add_argument("-t", "--text", default=None, help="Direct text string to naturalize")
    parser.add_argument("-o", "--output", default=None, help="Output destination file path")
    parser.add_argument("-p", "--preset", default="universal", choices=["universal", "academic", "business", "marketing", "conversational", "student", "metrics_only"], help="Processing profile preset (default: universal)")
    parser.add_argument("-a", "--analyze", default=None, help="Inspect text metrics only without transforming")
    parser.add_argument("--stdin", action="store_true", help="Read input text directly from standard input")
    parser.add_argument("--tier", default="AVERAGE", choices=["WEAK", "AVERAGE", "EXCELLENT"], help="Student simulation tier (if preset=student)")
    parser.add_argument("--flaws", type=float, default=None, help="Manual human flaw injection intensity (0.0 to 1.0)")
    parser.add_argument("--no-citations", action="store_true", help="Disable citation and legal statute protection")
    parser.add_argument("--no-slop", action="store_true", help="Disable AI hallmark cliché cleansing")
    parser.add_argument("--no-burstiness", action="store_true", help="Disable sentence cadence and burstiness sculpting")
    parser.add_argument("--json", action="store_true", help="Emit structured JSON output")
    parser.add_argument("-q", "--quiet", action="store_true", help="Suppress banner and auxiliary logs")
    parser.add_argument("--slm", action="store_true", help="Enable local Small Language Model (GGUF) neural rewriting")
    parser.add_argument("--model-path", default=None, help="Explicit path to local .gguf model file")
    parser.add_argument("--model-tier", default="auto", choices=["auto", "standard", "pro"], help="Model tier calibration (default: auto)")

    args = parser.parse_args(argv)

    if not args.json:
        print_banner(quiet=args.quiet)

    cfg = build_config_from_args(args)

    # 1. Analyze Mode
    if args.analyze is not None:
        return handle_analyze_mode(args.analyze, args)

    # 2. Stdin Mode
    if args.stdin:
        input_text = sys.stdin.read()
        return handle_text_mode(input_text, cfg, args)

    # 3. Direct Text Mode
    if args.text is not None:
        return handle_text_mode(args.text, cfg, args)

    # 4. File Mode
    if args.file is not None:
        file_path = args.file
        if not os.path.exists(file_path):
            print(f"  {CLR_RED}Error: File not found:{CLR_RESET} {file_path}", file=sys.stderr)
            return 1

        lower_path = file_path.lower()
        if lower_path.endswith(".docx"):
            out_file = args.output
            if not out_file:
                base, ext = os.path.splitext(file_path)
                out_file = f"{base}_humanized{ext}"
            return handle_docx_mode(file_path, out_file, cfg, args)
        else:
            # Plain text / Markdown file
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
            return handle_text_mode(content, cfg, args)

    # No input provided: show help
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
