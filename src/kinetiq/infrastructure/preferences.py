"""Guest profile preferences (A-03)."""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.orm import Session

from kinetiq.infrastructure.db import GuestPreferences


@dataclass(slots=True)
class PreferencesDTO:
    locale: str
    theme: str
    units: str
    display_name: str | None


def get_or_create_preferences(session: Session, owner_id: str) -> PreferencesDTO:
    row = session.get(GuestPreferences, owner_id)
    if row is None:
        row = GuestPreferences(owner_id=owner_id)
        session.add(row)
        session.commit()
        session.refresh(row)
    return PreferencesDTO(
        locale=row.locale,
        theme=row.theme,
        units=row.units,
        display_name=row.display_name,
    )


def update_preferences(
    session: Session,
    owner_id: str,
    *,
    locale: str | None = None,
    theme: str | None = None,
    units: str | None = None,
    display_name: str | None = None,
) -> PreferencesDTO:
    row = session.get(GuestPreferences, owner_id)
    if row is None:
        row = GuestPreferences(owner_id=owner_id)
        session.add(row)
    if locale is not None:
        if locale not in {"tr", "en"}:
            raise ValueError("locale must be tr or en")
        row.locale = locale
    if theme is not None:
        if theme not in {"dark", "light"}:
            raise ValueError("theme must be dark or light")
        row.theme = theme
    if units is not None:
        if units not in {"metric", "imperial"}:
            raise ValueError("units must be metric or imperial")
        row.units = units
    if display_name is not None:
        name = display_name.strip()
        if len(name) > 64:
            raise ValueError("display_name too long")
        row.display_name = name or None
    session.commit()
    session.refresh(row)
    return PreferencesDTO(
        locale=row.locale,
        theme=row.theme,
        units=row.units,
        display_name=row.display_name,
    )