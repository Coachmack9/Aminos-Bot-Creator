"""Claude API access. Credentials come from the environment (ANTHROPIC_API_KEY or `ant auth login`)."""
import os

import anthropic

MODEL = "claude-opus-5-6"
_client = None


class GenerationError(RuntimeError):
    """Raised when Claude cannot produce a usable answer."""


def get_client():
    global _client
    if _client is None:
        # ONBOARDING_ANTHROPIC_KEY is for hosted sessions that reserve ANTHROPIC_API_KEY.
        key = os.environ.get("ONBOARDING_ANTHROPIC_KEY") or None
        _client = anthropic.Anthropic(api_key=key) if key else anthropic.Anthropic()
    return _client


def ask(system, user, max_tokens=8000):
    """Send one request and return the text of the reply.

    Uses the server-side refusal fallback so a safety decline is retried automatically.
    """
    try:
        response = get_client().beta.messages.create(
            model=MODEL,
            max_tokens=max_tokens,
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            output_config={"effort": "medium"},
            system=system,
            messages=[{"role": "user", "content": user}],
        )
    except anthropic.AuthenticationError as exc:
        raise GenerationError(
            "No valid Anthropic credentials. Set ANTHROPIC_API_KEY or run `ant auth login`."
        ) from exc
    except anthropic.RateLimitError as exc:
        raise GenerationError("Rate limited by the API. Wait a minute and try again.") from exc
    except anthropic.APIConnectionError as exc:
        raise GenerationError("Could not reach the Anthropic API. Check the network.") from exc
    except anthropic.APIStatusError as exc:
        raise GenerationError(f"API error {exc.status_code}: {exc.message}") from exc

    if response.stop_reason == "refusal":
        raise GenerationError("Claude declined this request.")
    if response.stop_reason == "max_tokens":
        raise GenerationError("The answer was cut off. Try fewer pages or a shorter brief.")
    return "".join(block.text for block in response.content if block.type == "text").strip()
