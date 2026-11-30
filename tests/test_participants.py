from datetime import UTC, datetime

from db import rules
from db.models import Circle
from ui.cards import participants_embed


def test_active_participant_for_finds_by_discord_id(session, make_circle, make_user, make_participant):
    circle = make_circle()
    user = make_user("123")
    participant = make_participant(circle, user)

    found = rules.active_participant_for(session, circle.id, "123")

    assert found is not None
    assert found.id == participant.id
    assert rules.active_participant_for(session, circle.id, "999") is None


def test_active_participant_for_skips_withdrawn_and_other_circles(
    session, make_circle, make_user, make_participant
):
    circle = make_circle()
    other = make_circle(name="Other")
    gone = make_participant(circle, make_user("456"))
    gone.withdrawn_at = datetime.now(UTC)
    make_participant(other, make_user("789"))
    session.flush()

    assert rules.active_participant_for(session, circle.id, "456") is None
    assert rules.active_participant_for(session, circle.id, "789") is None


def test_participants_embed_shows_names_and_state():
    circle = Circle(name="Xmas", owner_id=1, discord_server_id=1)
    rows = [
        ("111", True, True, True),
        ("222", False, False, False),
    ]

    embed = participants_embed(circle, rows)

    field = embed.fields[0]
    assert field.name == "Participants (2, 1 ready)"
    assert "<@111>" in field.value
    assert "✅ ready" in field.value
    assert "organizer" in field.value
    assert "<@222>" in field.value
    assert "⏳ not ready" in field.value
    assert "no address" in field.value


def test_participants_embed_truncates_long_lists():
    circle = Circle(name="Xmas", owner_id=1, discord_server_id=1)
    rows = [(str(1000 + i), False, False, False) for i in range(25)]

    embed = participants_embed(circle, rows)

    assert "…and 5 more" in embed.fields[0].value


def test_participants_embed_handles_an_empty_event():
    circle = Circle(name="Xmas", owner_id=1, discord_server_id=1)

    embed = participants_embed(circle, [])

    assert embed.fields[0].value == "Nobody yet"
