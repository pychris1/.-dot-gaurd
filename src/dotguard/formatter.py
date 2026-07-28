"""Colored and formatted output for dotguard."""

from __future__ import annotations

try:
    from colorama import Fore, Style, init
    init(autoreset=True)
    COLORS_ENABLED = True
except ImportError:
    COLORS_ENABLED = False

from dotguard.validator import Issue, Severity


def format_issue(issue: Issue) -> str:
    """Format an issue with color, icon, and helpful hint."""
    if not COLORS_ENABLED:
        return str(issue)

    if issue.severity == Severity.ERROR:
        icon = "✖"
        color = Fore.RED
        hint = _get_error_hint(issue.key, issue.message)
    elif issue.severity == Severity.WARNING:
        icon = "⚠"
        color = Fore.YELLOW
        hint = _get_warning_hint(issue.key, issue.message)
    else:
        icon = "ℹ"
        color = Fore.BLUE
        hint = None

    # Main line
    main_line = f"{color}{icon} {issue.key}{Style.RESET_ALL}: {issue.message}"

    # Add hint if available
    if hint:
        hint_line = f"  {Fore.CYAN}→ {hint}{Style.RESET_ALL}"
        return f"{main_line}\n{hint_line}"

    return main_line


def format_summary(errors: int, warnings: int) -> str:
    """Format the summary line with counts."""
    if not COLORS_ENABLED:
        parts = []
        if errors:
            parts.append(f"{errors} error{'s' if errors != 1 else ''}")
        if warnings:
            parts.append(f"{warnings} warning{'s' if warnings != 1 else ''}")
        if not parts:
            return "All checks passed! ✓"
        return f"{', '.join(parts)} found."

    if not errors and not warnings:
        return f"{Fore.GREEN}✓ All checks passed!{Style.RESET_ALL}"

    parts = []
    if errors:
        error_text = f"{errors} error{'s' if errors != 1 else ''}"
        parts.append(f"{Fore.RED}{error_text}{Style.RESET_ALL}")
    if warnings:
        warning_text = f"{warnings} warning{'s' if warnings != 1 else ''}"
        parts.append(f"{Fore.YELLOW}{warning_text}{Style.RESET_ALL}")

    return f"{', '.join(parts)} found."


def format_git_error(error: str) -> str:
    """Format git-related errors."""
    if not COLORS_ENABLED:
        return f"[ERROR] GIT: {error}"

    # Extract the action suggested in the error
    lines = error.split("Run:")
    main_msg = lines[0].strip()
    command = lines[1].strip() if len(lines) > 1 else None

    result = f"{Fore.RED}✖ Git Security{Style.RESET_ALL}: {main_msg}"
    if command:
        result += f"\n  {Fore.CYAN}→ Run: {command}{Style.RESET_ALL}"
    return result


def _get_error_hint(key: str, message: str) -> str | None:
    """Get helpful hint for error messages."""
    if "missing from .env" in message:
        return f"Add {key}=<value> to your .env file"
    if "has no value" in message:
        return f"Set {key} to a real value (not empty)"
    if "has a placeholder value" in message:
        return f"Replace {key} with an actual value before deploying"
    if "not in .env.example" in message:
        return f"Remove {key} from .env or add it to .env.example"
    return None


def _get_warning_hint(key: str, message: str) -> str | None:
    """Get helpful hint for warning messages."""
    if "value is empty" in message:
        return f"Consider setting {key} or removing it from .env"
    if "looks like a placeholder" in message:
        return f"Update {key} with a real value before deploying"
    if "not in .env.example" in message:
        return f"Either remove {key} from .env or add it to .env.example"
    return None