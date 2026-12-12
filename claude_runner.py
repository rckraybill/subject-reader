# Manages Claude API calls and prompt execution

import subprocess
import tempfile
import os
import time


def build_prompt(template_path, slots):
    """
    Read a markdown template file and fill {{key}} placeholders from slots dict.

    Args:
        template_path: Path to the template file.
        slots: Dict of key → value substitutions.

    Returns:
        The filled template string.

    Raises:
        FileNotFoundError: If template_path does not exist.
    """
    if not os.path.exists(template_path):
        raise FileNotFoundError(
            f"Template file not found: {template_path}"
        )

    with open(template_path, "r", encoding="utf-8") as f:
        template = f.read()

    for key, value in slots.items():
        template = template.replace("{{" + key + "}}", value)

    return template


def run_claude(prompt, max_retries=5, retry_wait=65, timeout=300):
    """
    Run `claude --print` with the given prompt via stdin piping through a temp file.

    Handles rate limiting with retries, timeouts, and non-zero exit codes.

    Args:
        prompt: The full prompt string to send to Claude.
        max_retries: Maximum number of attempts before giving up.
        retry_wait: Seconds to wait between retries on rate limit.

    Returns:
        Claude's response as a stripped string, or None on failure.
    """
    tmp_path = None
    attempt = 0

    try:
        # Write prompt to a named temp file so we avoid shell argument length limits
        with tempfile.NamedTemporaryFile(
            delete=False, suffix=".txt", mode="w", encoding="utf-8"
        ) as tmp:
            tmp.write(prompt)
            tmp_path = tmp.name

        # Remove CLAUDECODE env var so claude can run outside an active session
        env = os.environ.copy()
        env.pop("CLAUDECODE", None)

        while attempt < max_retries:
            attempt += 1
            try:
                with open(tmp_path, "r", encoding="utf-8") as prompt_file:
                    result = subprocess.run(
                        ["claude", "--print"],
                        stdin=prompt_file,
                        capture_output=True,
                        text=True,
                        timeout=timeout,
                        env=env,
                    )

                if result.returncode == 0:
                    return result.stdout.strip()

                # Check for rate limit signals in stdout or stderr
                combined = (result.stdout or "") + (result.stderr or "")
                if any(
                    signal in combined
                    for signal in ("rate limit", "RateLimitError", "429")
                ):
                    print(
                        f"Rate limit hit (attempt {attempt}/{max_retries}). "
                        f"Waiting {retry_wait}s before retry..."
                    )
                    time.sleep(retry_wait)
                    continue

                # Other non-zero exit
                print(f"Claude exited with code {result.returncode}.")
                if result.stderr:
                    print(f"stderr: {result.stderr.strip()}")
                if result.stdout:
                    print(f"stdout: {result.stdout.strip()[:300]}")
                return None

            except subprocess.TimeoutExpired:
                print(f"Claude timed out on attempt {attempt}/{max_retries}.")
                return None

        print(f"All {max_retries} retries exhausted. Giving up.")
        return None

    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)


if __name__ == "__main__":
    test_prompt = "Say hello in one word."
    print(f"Sending test prompt: {test_prompt!r}")
    response = run_claude(test_prompt)
    if response is not None:
        print(f"Response: {response}")
    else:
        print("No response received.")
