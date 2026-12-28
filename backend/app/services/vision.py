"""Fotoğraftan malzeme tanıma. Sahibi: Talha (WBS-3.2).

Kurallar (plan):
- Her fotoğraf için TEK yapay zekâ çağrısı, otomatik tekrar yok.
- Yapay zekâ SADECE ortak malzeme listesinden seçer.
- Sonuç iki grup: "sure" (emin) ve "unsure" (emin değil).

Sağlayıcılar (.env içindeki VISION_PROVIDER):
- "gemini": Google Gemini (gerçek tanıma, ücretsiz GEMINI_API_KEY: aistudio.google.com)
- "claude": Anthropic Claude (gerçek tanıma, ücretli ANTHROPIC_API_KEY)
- "mock":   API anahtarı olmadan geliştirme/test; her fotoğrafa AYNI cevabı verir.
`build_prompt` ve `parse_response` sağlayıcıdan bağımsızdır ve test edilmiştir.
"""
import base64
import json
import re

import anthropic
import httpx
from google import genai
from google.genai import errors as genai_errors
from google.genai import types as genai_types

from ..config import settings
from ..ingredients_list import COMMON_INGREDIENTS, normalize


class VisionError(Exception):
    """Kullanıcıya gösterilebilir hata: arayüz manuel seçime düşer."""


def build_prompt(allowed: list[str] = COMMON_INGREDIENTS) -> str:
    return (
        "You see a photo of a fridge, a fridge drawer or a kitchen counter. Identify the food ingredients "
        "that are visible, including items in packages, jars or bottles when the label or shape makes them clear.\n"
        "Choose ONLY from this list (use the exact spelling): " + ", ".join(allowed) + ".\n"
        "Map close variants to the nearest list item (e.g. cherry tomatoes -> tomato, red onion -> onion, "
        "scallions -> green onion, any lettuce or salad leaves -> lettuce).\n"
        "Put an item in \"sure\" if it is clearly visible, in \"unsure\" if you think it is there but "
        "are not certain. Do not list anything that is not in the list.\n"
        'Answer with JSON only, like: {"sure": ["egg"], "unsure": ["cheese"]}'
    )


def parse_response(text: str, allowed: list[str] = COMMON_INGREDIENTS) -> dict[str, list[str]]:
    """Model cevabını güvenle ayrıştırır; listede olmayanları atar, tekrarları temizler."""
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        raise VisionError("Yapay zekâ cevabı okunamadı.")
    try:
        data = json.loads(match.group(0))
    except json.JSONDecodeError as exc:
        raise VisionError("Yapay zekâ cevabı okunamadı.") from exc
    allowed_set = {normalize(a) for a in allowed}

    def clean(items) -> list[str]:
        if not isinstance(items, list):
            return []
        out = []
        for it in items:
            if isinstance(it, str) and normalize(it) in allowed_set and normalize(it) not in out:
                out.append(normalize(it))
        return out

    sure = clean(data.get("sure"))
    unsure = [i for i in clean(data.get("unsure")) if i not in sure]
    return {"sure": sure, "unsure": unsure}


class VisionProvider:
    is_demo = False

    def ask(self, prompt: str, schema: dict, image: bytes | None = None, content_type: str = "") -> str:
        """Tek yapay zekâ çağrısı; şemaya uyan JSON metni döner. Hata olursa VisionError."""
        raise VisionError("Yapay zekâ sağlayıcısı ayarlanmamış.")

    def recognize(self, image: bytes, content_type: str) -> dict[str, list[str]]:
        return parse_response(self.ask(build_prompt(), response_schema(), image, content_type))


class MockVisionProvider(VisionProvider):
    """Geliştirme ve testler için: API anahtarı gerektirmez, sabit bir sonuç döner."""

    is_demo = True

    def recognize(self, image: bytes, content_type: str) -> dict[str, list[str]]:
        return parse_response('{"sure": ["egg", "milk", "tomato"], "unsure": ["cheese"]}')


def response_schema(allowed: list[str] = COMMON_INGREDIENTS) -> dict:
    """Cevabı JSON'a ve SADECE listedeki adlara zorlar (enum)."""
    names = {"type": "array", "items": {"type": "string", "enum": allowed}}
    return {
        "type": "object",
        "properties": {"sure": names, "unsure": names},
        "required": ["sure", "unsure"],
        "additionalProperties": False,
    }


class ClaudeVisionProvider(VisionProvider):
    """Anthropic Claude ile tanıma. Plan kuralları: tek çağrı, otomatik tekrar yok, ~25 sn."""

    is_demo = False
    model = "claude-opus-5-5"

    def __init__(self, api_key: str, timeout: float = 25.0):
        if not api_key:
            raise VisionError("Yapay zekâ anahtarı (ANTHROPIC_API_KEY) ayarlanmamış.")
        self.client = anthropic.Anthropic(api_key=api_key, timeout=timeout, max_retries=0)

    def ask(self, prompt: str, schema: dict, image: bytes | None = None, content_type: str = "") -> str:
        content = [{"type": "text", "text": prompt}]
        if image is not None:
            content.insert(0, {"type": "image", "source": {
                "type": "base64",
                "media_type": content_type,
                "data": base64.standard_b64encode(image).decode(),
            }})
        try:
            response = self.client.beta.messages.create(
                model=self.model,
                max_tokens=8000,
                # Basit işler (sınıflandırma, çeviri): düşük efor hızlı cevap verir.
                output_config={"effort": "low", "format": {"type": "json_schema", "schema": schema}},
                # Model bir isteği reddederse API aynı isteği uygun bir yedek modelle tekrar dener.
                betas=["server-side-fallback-2026-07-01"],
                fallbacks="default",
                messages=[{"role": "user", "content": content}],
            )
        except anthropic.APITimeoutError as exc:
            raise VisionError("Yapay zekâ zamanında cevap vermedi.") from exc
        except anthropic.AuthenticationError as exc:
            raise VisionError("Yapay zekâ anahtarı geçersiz.") from exc
        except anthropic.RateLimitError as exc:
            raise VisionError("Yapay zekâ şu an çok yoğun, biraz sonra tekrar deneyin.") from exc
        except anthropic.BadRequestError as exc:
            raise VisionError("İstek yapay zekâya gönderilemedi.") from exc
        except anthropic.APIStatusError as exc:
            raise VisionError("Yapay zekâ servisinde bir hata oluştu.") from exc
        except anthropic.APIConnectionError as exc:
            raise VisionError("Yapay zekâ servisine bağlanılamadı.") from exc

        if response.stop_reason == "refusal":
            raise VisionError("Yapay zekâ bu isteği yanıtlamadı.")
        return next((b.text for b in response.content if b.type == "text"), "")


class GeminiVisionProvider(VisionProvider):
    """Google Gemini ile tanıma (ücretsiz kota). Kurallar Claude ile aynı: tek çağrı, tekrar yok, ~25 sn."""

    is_demo = False

    def __init__(self, api_key: str, model: str, timeout: float = 25.0):
        if not api_key:
            raise VisionError("Yapay zekâ anahtarı (GEMINI_API_KEY) ayarlanmamış.")
        self.model = model
        self.client = genai.Client(
            api_key=api_key,
            http_options=genai_types.HttpOptions(
                timeout=int(timeout * 1000), retry_options=genai_types.HttpRetryOptions(attempts=1)
            ),
        )

    def ask(self, prompt: str, schema: dict, image: bytes | None = None, content_type: str = "") -> str:
        contents = [prompt]
        if image is not None:
            contents.insert(0, genai_types.Part.from_bytes(data=image, mime_type=content_type))
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=contents,
                config=genai_types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_json_schema=schema,
                ),
            )
        except httpx.TimeoutException as exc:
            raise VisionError("Yapay zekâ zamanında cevap vermedi.") from exc
        except genai_errors.ClientError as exc:
            if exc.code == 429:
                raise VisionError("Ücretsiz kota doldu, biraz sonra tekrar deneyin.") from exc
            if exc.code in (400, 401, 403) and "API key" in str(exc):
                raise VisionError("Yapay zekâ anahtarı geçersiz.") from exc
            raise VisionError("İstek yapay zekâya gönderilemedi.") from exc
        except genai_errors.ServerError as exc:
            if exc.code in (503, 504):
                raise VisionError("Yapay zekâ şu an çok yoğun, biraz sonra tekrar deneyin.") from exc
            raise VisionError("Yapay zekâ servisinde bir hata oluştu.") from exc
        except genai_errors.APIError as exc:
            raise VisionError("Yapay zekâ servisinde bir hata oluştu.") from exc
        except httpx.TransportError as exc:
            raise VisionError("Yapay zekâ servisine bağlanılamadı.") from exc

        if not response.text:  # güvenlik filtresi vb. yüzünden boş cevap
            raise VisionError("Yapay zekâ bu isteği yanıtlamadı.")
        return response.text


def get_provider(timeout: float = 25.0) -> VisionProvider:
    name = settings.vision_provider.lower()
    if name == "mock":
        return MockVisionProvider()
    if name == "gemini":
        return GeminiVisionProvider(settings.gemini_api_key, settings.gemini_model, timeout)
    if name == "claude":
        return ClaudeVisionProvider(settings.anthropic_api_key, timeout)
    raise VisionError(f"Bilinmeyen yapay zekâ sağlayıcısı: {name}")
