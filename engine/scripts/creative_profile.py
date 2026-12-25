"""Resolve a reusable style profile into the existing recipe vocabulary."""
import json
from pathlib import Path
import re


FIELDS = {"schema_version", "name", "preferences", "colors", "language", "typography",
          "audio", "heading_transition", "ending"}
AUDIO_FIELDS = {"mode", "mix_target_lufs", "bed_gain_db"}
TOKEN = re.compile(r"\$color\.([a-z][a-z0-9_-]*)\Z")
HEX = re.compile(r"#[a-fA-F0-9]{6}\Z")


def resolve_profile(recipe, source):
    path = recipe.get("creative_profile")
    if path is None:
        return recipe, None
    if not isinstance(path, str) or not path.strip() or Path(path).is_absolute():
        raise ValueError("creative_profile must be a relative JSON path.")
    profile = json.loads((source / path).read_text(encoding="utf-8"))
    if not isinstance(profile, dict) or type(profile.get("schema_version")) is not int or profile["schema_version"] != 1:
        raise ValueError("creative_profile needs schema_version 1.")
    unknown = profile.keys() - FIELDS
    if unknown:
        raise ValueError(f"Unknown creative_profile fields: {', '.join(sorted(unknown))}.")
    for field in ("colors", "language", "typography", "audio", "preferences"):
        if field in profile and not isinstance(profile[field], dict):
            raise ValueError(f"creative_profile.{field} must be an object.")
    if profile.get("audio", {}).keys() - AUDIO_FIELDS:
        raise ValueError("Profile audio supports mode, mix_target_lufs and bed_gain_db. Select sound assets in the recipe.")
    colors = {**profile.get("colors", {}), **recipe.get("color_overrides", {})}
    for role, value in colors.items():
        if not TOKEN.fullmatch(f"$color.{role}") or not isinstance(value, str) or not HEX.fullmatch(value):
            raise ValueError(f"Color role {role!r} needs a lowercase identifier and a six-digit hex value.")

    used = set()

    def apply_colors(part):
        if isinstance(part, dict):
            return {key: apply_colors(value) for key, value in part.items()}
        if isinstance(part, list):
            return [apply_colors(value) for value in part]
        if isinstance(part, str) and part.startswith("$color."):
            match = TOKEN.fullmatch(part)
            if not match or match[1] not in colors:
                raise ValueError(f"Unknown color role: {part!r}")
            used.add(match[1])
            return colors[match[1]]
        return part

    result = dict(recipe)
    for field in ("language", "typography", "audio"):
        if field in profile or field in recipe:
            result[field] = {**profile.get(field, {}), **recipe.get(field, {})}
    if "heading_transition" in profile:
        result.setdefault("heading_transition", profile["heading_transition"])
    # The optional last card is authored like any other shot. This allows custom
    # fonts, a mark, an optional voice line and sound cues without brand macros.
    ending = recipe.get("ending", profile.get("ending", "as-authored"))
    marked = [shot["id"] for shot in recipe["shots"] if shot.get("end_card") is True]
    if ending not in ("as-authored", "none", "card"):
        raise ValueError("ending must be as-authored, none or card.")
    if marked and (len(marked) != 1 or len(recipe["shots"]) < 2 or marked[0] != recipe["shots"][-1]["id"]):
        raise ValueError("Mark at most one optional end_card, after the main film.")
    if ending == "card" and not marked:
        raise ValueError("ending=card requires a final shot marked end_card=true.")
    shots = recipe["shots"][:-1] if ending == "none" and marked else recipe["shots"]
    result["shots"] = [
        {**shot, **{key: apply_colors(shot[key]) for key in ("layers", "title") if key in shot}}
        for shot in shots
    ]
    if "objects" in recipe:
        result["objects"] = apply_colors(recipe["objects"])
    proof = {
        "schema_version": 1, "profile": path, "name": profile.get("name"),
        "preferences": profile.get("preferences", {}),
        "used_colors": {role: colors[role] for role in sorted(used)},
        "typography": result.get("typography"),
        "heading_transition": result.get("heading_transition", "stagger"),
        "ending": ending, "included_end_card": marked[0] if marked and ending != "none" else None,
    }
    return result, proof
