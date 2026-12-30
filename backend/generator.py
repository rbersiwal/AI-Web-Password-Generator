import logging
import random
import secrets
import string

logger = logging.getLogger(__name__)

WORDS = [
    "Cedar", "Orbit", "Maple", "Comet", "River", "Pixel", "Nova", "Falcon",
    "Amber", "Cloud", "Tiger", "Velvet", "Quartz", "Lemon", "Rocket", "Meadow",
]


def generate_password(length=16, options=None):
    options = options or {
        "uppercase": True,
        "lowercase": True,
        "numbers": True,
        "symbols": True,
    }

    groups = []

    if options.get("uppercase"):
        groups.append(string.ascii_uppercase)
    if options.get("lowercase"):
        groups.append(string.ascii_lowercase)
    if options.get("numbers"):
        groups.append(string.digits)
    if options.get("symbols"):
        groups.append("!@#$%^&*()-_=+[]{}?")

    if not groups:
        raise ValueError("At least one character group is required.")

    if length < len(groups):
        raise ValueError("Length is too short for selected character groups.")

    chars = [secrets.choice(group) for group in groups]
    alphabet = "".join(groups)
    chars.extend(secrets.choice(alphabet) for _ in range(length - len(chars)))

    secrets.SystemRandom().shuffle(chars)
    return "".join(chars)


def generate_memorable_password(preferences="", api_key=""):
    if api_key:
        try:
            from openai import OpenAI

            client = OpenAI(api_key=api_key)
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "Create one strong, memorable password. Return only "
                            "the password. Include mixed case, digits and "
                            "symbols; do not use personal data."
                        ),
                    },
                    {
                        "role": "user",
                        "content": (
                            f"Preference: {preferences or 'nature and space'}. "
                            "Make it 16-24 characters."
                        ),
                    },
                ],
                temperature=0.8,
                max_tokens=60,
            )

            value = response.choices[0].message.content.strip().strip('"')

            if 12 <= len(value) <= 64:
                return value, "openai"

        except Exception:
            logger.warning(
                "OpenAI generation failed. Using local password generation.",
                exc_info=True,
            )

    rng = random.SystemRandom()
    value = (
        f"{rng.choice(WORDS)}-{rng.choice(WORDS)}-"
        f"{rng.randrange(10, 100)}-{rng.choice('!@#$%')}"
    )
    return value, "local-fallback"