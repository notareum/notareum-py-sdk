""".nota file parser.

Parses a JSON string into a NotaFile dict with structural validation.
For full semantic validation use :mod:`notareum.core.nota.validator`.
"""

from __future__ import annotations

import json
from typing import Any

from ..errors import NotaParseError


_REQUIRED_FIELDS: tuple[str, ...] = ("version", "type", "chain", "resource", "signature")


def parse_nota(input_str: str) -> dict[str, Any]:
    """Parse a .nota file from a JSON string.

    Args:
        input_str: Raw JSON string content of a .nota file.

    Returns:
        Parsed NotaFile dict.

    Raises:
        NotaParseError: If input is not valid JSON or missing required top-level fields.
    """
    try:
        parsed = json.loads(input_str)
    except json.JSONDecodeError as err:
        raise NotaParseError(f"Invalid JSON: {err.msg}") from err
    except Exception as err:
        raise NotaParseError(f"Invalid JSON: {err}") from err

    if not isinstance(parsed, dict):
        raise NotaParseError("Root element must be a JSON object.")

    for field in _REQUIRED_FIELDS:
        if field not in parsed:
            raise NotaParseError(f'Missing required field: "{field}".')

    return parsed


def serialize_nota(nota: dict[str, Any]) -> str:
    """Serialize a NotaFile to a canonical JSON string.

    Keys are sorted alphabetically at each level and the output is
    indented with two spaces, matching the TypeScript serializer.

    Args:
        nota: The NotaFile to serialize.

    Returns:
        JSON string representation.
    """
    return json.dumps(nota, sort_keys=True, indent=2, ensure_ascii=False)
