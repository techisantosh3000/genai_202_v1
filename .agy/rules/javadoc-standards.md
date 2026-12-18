# Rule: Enforce Javadoc-Style Docstrings Everywhere

Apply these documentation standards to **every** Python module (`.py`), class, method, function, CLI script, and notebook helper function in `genai_201_v1`.

## Required Sections (Python Javadoc / Google-Style)
1. **Module / Script Header:** 1-2 sentence summary of purpose, plus `Usage:` example for scripts under `scripts/`.
2. **Classes:** Summary sentence + `Attributes:` block documenting each field and its type.
3. **Functions / Methods:**
   - Summary sentence (imperative mood).
   - `Args:` every parameter name, type, and meaning.
   - `Returns:` return type and meaning.
   - `Raises:` explicit exceptions raised (if any).
   - `Example:` minimal usage snippet for public helpers under `labs/`.

## Template
    def load_chat_model(provider: str = "ollama", temperature: float = 0.0):
        """Instantiate a chat model using the configured local or gateway provider.

        Args:
            provider (str): Model backend identifier ('ollama' or 'bodhi').
            temperature (float): Sampling temperature in the range [0.0, 1.0].

        Returns:
            BaseChatModel: Configured LangChain chat model instance.

        Raises:
            ValueError: If provider is unsupported or gateway flag is disabled.
        """

## Non-Negotiable Constraints
- Do not change runtime logic, signatures, or return types when adding docstrings.
- Preserve existing inline comments that explain why a workaround exists (e.g., Windows event-loop isolation, Qdrant :memory: fallback).
- Verify syntax with `python -m py_compile` after editing any `.py` file.
