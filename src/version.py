"""Single source of truth for the Forge product version.

Every User-Agent, update check and installer reads VERSION from here
(or from package.json, which a test keeps in sync with this file).
Bump the version HERE and in package.json together.
"""

VERSION = "1.3.0"


def user_agent(detail="public data only"):
    return f"PokemonShowdownForge/{VERSION} ({detail})"
