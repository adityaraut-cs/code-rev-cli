from coderev.config import (
    AI_PROVIDER,
    GOOGLE_API_KEY,
    ANTHROPIC_API_KEY,
    MODEL_NAME,
)

try:
    import google.generativeai as genai
except Exception:  # pragma: no cover - optional import during tests
    genai = None  # type: ignore

try:
    import anthropic
except Exception:  # pragma: no cover - optional import during tests
    anthropic = None  # type: ignore


def _ensure_gemini_client():
    if genai is None:
        raise RuntimeError(
            "google-generativeai is not installed. Please install dependencies."
        )
    if not GOOGLE_API_KEY:
        raise RuntimeError(
            "GOOGLE_API_KEY is not set. Add it to your environment/.env file."
        )
    genai.configure(api_key=GOOGLE_API_KEY)
    return genai.GenerativeModel(MODEL_NAME)


def _ensure_claude_client():
    if anthropic is None:
        raise RuntimeError(
            "anthropic is not installed. Please install dependencies."
        )
    if not ANTHROPIC_API_KEY:
        raise RuntimeError(
            "ANTHROPIC_API_KEY is not set. Add it to your environment/.env file."
        )
    return anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)


def review_code(code: str, fence_label: str = "") -> str:
    """Send code to the selected provider and return review feedback.

    This implementation avoids accessing response.text directly, as it may raise
    when the model returns no valid parts or is blocked. We instead walk the
    candidates/parts safely and return a clear message if nothing is available.
    """
    try:
        fence = fence_label.strip()
        fence_header = (fence if fence else "")
        code_block = (
            ("```" + fence_header + "\n" + code + "\n```") if fence else ("```\n" + code + "\n```")
        )
        prompt = (
            "You are an expert code reviewer. Provide concise, actionable feedback "
            "with specific references to lines, potential bugs, readability, performance, "
            "security, and maintainability. If code is fine, say so briefly.\n\n"
            "Review the following code and suggest fixes if there are syntax errors.\n\n"
            "Code:\n" + code_block
        )

        if AI_PROVIDER == "claude":
            client = _ensure_claude_client()
            # Claude Messages API
            response = client.messages.create(
                model=MODEL_NAME,
                max_tokens=2000,
                temperature=0.7,
                messages=[
                    {"role": "user", "content": prompt},
                ],
            )
            # Extract text from Claude response
            try:
                parts = getattr(response, "content", []) or []
                text_chunks = []
                for part in parts:
                    if getattr(part, "type", "") == "text":
                        text_chunks.append(getattr(part, "text", ""))
                extracted = "\n".join([t for t in text_chunks if t]).strip()
                if extracted:
                    return extracted
            except Exception:
                pass
            return "No response content from Claude."

        # Default: Gemini
        model = _ensure_gemini_client()
        # Gemini path
        # Configure safer generation while avoiding over-blocking simple prompts
        safety_settings = None
        try:
            # Build permissive safety settings to reduce overzealous blocking
            safety_settings = {
                genai.types.HarmCategory.HARM_CATEGORY_HARASSMENT: genai.types.HarmBlockThreshold.BLOCK_NONE,
                genai.types.HarmCategory.HARM_CATEGORY_HATE_SPEECH: genai.types.HarmBlockThreshold.BLOCK_NONE,
                genai.types.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: genai.types.HarmBlockThreshold.BLOCK_NONE,
                genai.types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: genai.types.HarmBlockThreshold.BLOCK_NONE,
            }
        except Exception:
            safety_settings = None

        generation_config = {
            "temperature": 0.7,
            "max_output_tokens": 2000,
        }

        response = model.generate_content(
            prompt,
            safety_settings=safety_settings,  # type: ignore[arg-type]
            generation_config=generation_config,  # type: ignore[arg-type]
        )

        # Safely extract text without using response.text quick accessor
        extracted_text: str = ""
        candidates = getattr(response, "candidates", None)
        if candidates:
            for candidate in candidates:
                content = getattr(candidate, "content", None)
                parts = getattr(content, "parts", None) if content else None
                if parts:
                    for part in parts:
                        part_text = getattr(part, "text", None)
                        if part_text:
                            extracted_text += (part_text + "\n")
                if extracted_text:
                    break

        if extracted_text.strip():
            return extracted_text.strip()

        # Provide diagnostics if the model returned no text
        finish_reason = None
        try:
            if candidates and len(candidates) > 0:
                finish_reason = getattr(candidates[0], "finish_reason", None)
        except Exception:
            finish_reason = None

        return (
            "No response content from Gemini"
            + (f" (finish_reason={finish_reason})" if finish_reason is not None else "")
            + "."
        )
    except Exception as exc:  # Provide graceful fallback
        provider = AI_PROVIDER
        return (
            f"[{provider} error] "
            + str(exc)
            + "\nFalling back to stub review: "
            + f"Review for {len(code.splitlines())} lines of code:\n- Looks good!"
        )


def ask_prompt(prompt: str) -> str:
    """Send an arbitrary prompt to the selected provider and return the response text or diagnostics."""
    try:
        if AI_PROVIDER == "claude":
            client = _ensure_claude_client()
            response = client.messages.create(
                model=MODEL_NAME,
                max_tokens=256,
                temperature=0.7,
                messages=[{"role": "user", "content": prompt}],
            )
            try:
                parts = getattr(response, "content", []) or []
                text_chunks = []
                for part in parts:
                    if getattr(part, "type", "") == "text":
                        text_chunks.append(getattr(part, "text", ""))
                extracted = "\n".join([t for t in text_chunks if t]).strip()
                if extracted:
                    return extracted
            except Exception:
                pass
            return "No response content from Claude."

        model = _ensure_gemini_client()
        safety_settings = None
        try:
            safety_settings = {
                genai.types.HarmCategory.HARM_CATEGORY_HARASSMENT: genai.types.HarmBlockThreshold.BLOCK_NONE,
                genai.types.HarmCategory.HARM_CATEGORY_HATE_SPEECH: genai.types.HarmBlockThreshold.BLOCK_NONE,
                genai.types.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: genai.types.HarmBlockThreshold.BLOCK_NONE,
                genai.types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: genai.types.HarmBlockThreshold.BLOCK_NONE,
            }
        except Exception:
            safety_settings = None

        generation_config = {
            "temperature": 0.7,
            "max_output_tokens": 256,
        }

        response = model.generate_content(
            prompt,
            safety_settings=safety_settings,  # type: ignore[arg-type]
            generation_config=generation_config,  # type: ignore[arg-type]
        )

        extracted_text: str = ""
        candidates = getattr(response, "candidates", None)
        if candidates:
            for candidate in candidates:
                content = getattr(candidate, "content", None)
                parts = getattr(content, "parts", None) if content else None
                if parts:
                    for part in parts:
                        part_text = getattr(part, "text", None)
                        if part_text:
                            extracted_text += (part_text + "\n")
                if extracted_text:
                    break

        if extracted_text.strip():
            return extracted_text.strip()

        finish_reason = None
        try:
            if candidates and len(candidates) > 0:
                finish_reason = getattr(candidates[0], "finish_reason", None)
        except Exception:
            finish_reason = None
        return (
            "No response content from Gemini"
            + (f" (finish_reason={finish_reason})" if finish_reason is not None else "")
            + "."
        )
    except Exception as exc:
        provider = AI_PROVIDER
        return f"[{provider} error] " + str(exc)


def diagnose() -> str:
    """Return a human-readable diagnosis of configuration and connectivity."""
    if AI_PROVIDER == "claude":
        import_status = "ok" if anthropic is not None else "missing"
        key_status = "set" if ANTHROPIC_API_KEY else "missing"
        model_name = MODEL_NAME
        if anthropic is None:
            return (
                "Provider: claude\n"
                "SDK: missing\n"
                "ANTHROPIC_API_KEY: " + key_status + "\n"
                "Model: " + model_name + "\n"
                "Action: pip install anthropic"
            )
        try:
            client = _ensure_claude_client()
            # minimal probe
            resp = client.messages.create(
                model=model_name,
                max_tokens=1,
                messages=[{"role": "user", "content": "ping"}],
            )
            parts = getattr(resp, "content", []) or []
            return (
                "Provider: claude\n"
                "SDK: "
                + import_status
                + "\nANTHROPIC_API_KEY: "
                + key_status
                + "\nModel: "
                + model_name
                + f"\nProbe: ok (parts={len(parts)})"
            )
        except Exception as exc:
            return (
                "Provider: claude\n"
                "SDK: "
                + import_status
                + "\nANTHROPIC_API_KEY: "
                + key_status
                + "\nModel: "
                + model_name
                + "\nProbe: error: "
                + str(exc)
            )

    # Default: gemini
    import_status = "ok" if genai is not None else "missing"
    key_status = "set" if GOOGLE_API_KEY else "missing"
    model_name = MODEL_NAME
    if genai is None:
        return (
            "Provider: gemini\n"
            "SDK: missing\n"
            "GOOGLE_API_KEY: " + key_status + "\n"
            "Model: " + model_name + "\n"
            "Action: pip install google-generativeai"
        )
    try:
        model = _ensure_gemini_client()
        probe = model.generate_content("ping")
        num_candidates = len(getattr(probe, "candidates", []) or [])
        return (
            "Provider: gemini\n"
            "SDK: "
            + import_status
            + "\nGOOGLE_API_KEY: "
            + key_status
            + "\nModel: "
            + model_name
            + f"\nProbe: ok (candidates={num_candidates})"
        )
    except Exception as exc:
        return (
            "Provider: gemini\n"
            "SDK: "
            + import_status
            + "\nGOOGLE_API_KEY: "
            + key_status
            + "\nModel: "
            + model_name
            + "\nProbe: error: "
            + str(exc)
        )

