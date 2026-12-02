"""Local answer presentation. Reviewed translations are gated by exact source content.

Retrieval, source reloads, safety classifications and provenance stay authoritative.
No external generation or guessed translations run here.
"""

import re

from app.services.chatbot.models import Language
from app.services.chatbot.owner_source import Passage

GREETINGS = {
    "en": "Hi there! 👋 I can help with campus life, student services and getting around VGU. What would you like to know?",
    "de": "Hallo! 👋 Ich helfe dir gern bei Fragen zum Campusleben, zu Angeboten für Studierende und zur Orientierung an der VGU. Was möchtest du wissen?",
}


def greeting(text: str) -> bool:
    # Whole utterances only: a greeting must never swallow a factual question.
    normalized = " ".join(re.findall(r"[^\W_]+", text.casefold()))
    return normalized in {
        "hi",
        "hello",
        "hey",
        "hi can you help me",
        "hello can you help me",
        "can you help me",
        "hallo",
        "hey kannst du mir helfen",
        "hallo kannst du mir helfen",
        "kannst du mir helfen",
        "guten tag",
    }


def normalized(text: str) -> str:
    return " ".join(text.split())


# These are presentation pairs, not retrieval aliases or an independent facts store.
# A pair is usable only when the selected live passage exactly matches its evidence.
_REVIEWED = (
    (
        "If you crave more variety, please head outside the D9 gate and explore the many restaurants they have, both at lunchtime and evening time.",
        "For more places to eat, head outside D9 Gate. You’ll find restaurants serving lunch and evening meals.",
        "Wenn du mehr Auswahl möchtest, geh durch das D9-Tor nach draußen. Dort findest du Restaurants für das Mittag- und Abendessen.",
    ),
    (
        "Outdoor A stadium for various outdoor sports 02 tennis courts and 02 basketball courts with lights",
        "Outdoors, you can use the stadium, two tennis courts and two basketball courts with lighting.",
        "Draußen gibt es ein Stadion, zwei Tennisplätze und zwei Basketballplätze mit Beleuchtung.",
    ),
    (
        "Laundry At the EVA laundry place, the Laundry Place next to the Automobile Repair shop, or the cheap food place on D9 Street.",
        "You can do your laundry at the EVA laundry place, at the Laundry Place next to the Automobile Repair shop, or at the cheap food place on D9 Street.",
        "Du kannst deine Wäsche bei EVA, bei der Wäscherei neben der Autowerkstatt oder beim günstigen Imbiss in der D9-Straße waschen lassen.",
    ),
    (
        "Food and beverage:Street food locations right outside the campus It takes only 5 minutes to walk out the road next to the campus where you can have plenty of food and beverages options for your daily meals.",
        "You’ll find street-food stands just outside the campus. The road next to campus is about a five-minute walk away, with plenty of places to get food and drinks.",
        "Direkt vor dem Campus findest du Streetfood-Stände. Die Straße neben dem Campus erreichst du in etwa fünf Minuten zu Fuß. Dort gibt es viele Möglichkeiten, etwas zu essen oder zu trinken.",
    ),
    (
        "Just remember to write your name on your bag so they can identify it later.",
        "Write your name on your laundry bag so it can be identified later.",
        "Schreib deinen Namen auf den Wäschebeutel, damit er dir später zugeordnet werden kann.",
    ),
    (
        "You can pick up your clothes 24 hours afterwards.",
        "You can usually pick up your clothes after 24 hours. Check the collection time when you drop them off.",
        "Du kannst deine Wäsche normalerweise nach 24 Stunden abholen. Frag bei der Abgabe nach, wann sie fertig ist.",
    ),
)


def present(passage: Passage, language: Language) -> str | None:
    if passage.policy != "owner_provided":
        return None
    content = normalized(passage.text)
    for source, en, de in _REVIEWED:
        if content == source:
            return de if language == "de" else en
    # Already conversational English prose can be lightly edited without changing facts.
    # Tables, lists, links and sentence fragments need editorial review or future RAG.
    if language == "de":
        return None
    body = passage.text.strip()
    lines = body.splitlines()
    if lines and lines[0].lstrip("# ").strip() == passage.section:
        body = "\n".join(lines[1:])
    if body.startswith(passage.section):
        body = body[len(passage.section) :].lstrip(" :\n")
    body = normalized(body)
    if (
        not body
        or len(body) > 1600
        or re.search(r"https?://|[\[\]<>|]|\b(?:source|guide|original|unverified)\b", body, re.I)
        or not re.match(r"(?:The |There |You |It |A |An |We |Students |Free )", body)
        or not body.endswith((".", "!", "?"))
        or passage.time_sensitive
    ):
        return None
    return body
