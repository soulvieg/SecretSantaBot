from datetime import datetime

import discord

from db.models import Circle
from times import discord_ts

STATUS = {
    "open": "Singup open",
    "collecting": "Collecting info",
    "drawn": "Names drawn",
    "closed": "Closed",
}


def _budget(circle: Circle) -> str:
    if circle.budget is None:
        return "No budget set"
    return f"{circle.budget / 100:.2f} {circle.currency}"



def _date(val: datetime | None, fallback: str) -> str:
    return discord_ts(val) if val is not None else fallback

def join_card(circle: Circle, participants: int, owner_id: str) -> discord.Embed:
    embed = discord.Embed(title=f"🎄 {circle.name}", color=discord.Color.green())
    embed.add_field(name="Budget", value=_budget(circle), inline=True)
    embed.add_field(name="Participants", value=str(participants), inline=True)
    embed.add_field(name="Signup deadline", value=_date(circle.signup_deadline, "Closed by organizer"), inline=False)
    embed.add_field(name="Exchange date", value=_date(circle.exchange_date, "Not set"), inline=False)
    embed.add_field(name="Status", value=STATUS.get(circle.status, circle.status), inline=False)
    embed.set_footer(text=f"Organizer: <@{owner_id}>")
    return embed


def status_card(circle: Circle, participants: int, owner_id: str, identity: str) -> discord.Embed:
    embed = join_card(circle=circle, participants=participants, owner_id=owner_id)
    embed.add_field(name="You are", value=identity, inline=False)
    return embed


def participants_embed(
    circle: Circle, rows: list[tuple[str, bool, bool, bool]], max_lines: int = 20
) -> discord.Embed:
    """rows: (discord_id, ready, has_contact, is_owner)."""
    ready = sum(1 for _, is_ready, _, _ in rows if is_ready)
    embed = discord.Embed(
        title=f"🎅 {circle.name} — participants",
        color=discord.Color.red(),
    )
    lines: list[str] = []
    for discord_id, is_ready, has_contact, is_owner in rows[:max_lines]:
        marks = ["✅ ready" if is_ready else "⏳ not ready"]
        marks.append("address saved" if has_contact else "no address")
        if is_owner:
            marks.append("organizer")
        lines.append(f"<@{discord_id}> — {', '.join(marks)}")
    if len(rows) > max_lines:
        lines.append(f"…and {len(rows) - max_lines} more")
    embed.add_field(
        name=f"Participants ({len(rows)}, {ready} ready)",
        value="\n".join(lines)[:1020] if lines else "Nobody yet",
        inline=False,
    )
    return embed
