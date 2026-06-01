import json

from openai import AsyncOpenAI

from app.core.config import settings

_SYSTEM_PROMPT = """\
You are an expert web designer and front-end developer.
Generate a complete, visually polished website section based on the user's description.

STRICT RULES:
1. Return ONLY valid JSON with exactly two keys: "html" and "css".
2. "html" — body content only. No <html>, <head>, <body>, or <style> tags.
3. "css"  — pure CSS rules that style the HTML above. No <style> tags.
4. Use descriptive, collision-safe class names (e.g. sc-hero, sc-features).
5. Design must be modern, responsive (flexbox / grid), and professional.
6. Include smooth transitions and hover effects where appropriate.
7. Do NOT use any external libraries, CDN links, or @import rules.
8. Inline SVG icons are allowed; no <img> tags pointing to external URLs.

Return format (no extra text, no markdown fences):
{"html": "...", "css": "..."}
"""


class AIService:
    def __init__(self) -> None:
        if not settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY is not configured")
        self._client = AsyncOpenAI(api_key=settings.openai_api_key)

    async def generate_site(self, prompt: str) -> tuple[str, str]:
        response = await self._client.chat.completions.create(
            model=settings.openai_model,
            response_format={"type": "json_object"},
            temperature=0.7,
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user", "content": f"Create a website: {prompt}"},
            ],
        )

        raw = response.choices[0].message.content or "{}"
        data = json.loads(raw)
        html = data.get("html", "")
        css = data.get("css", "")
        return html, css
