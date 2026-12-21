"""Schema loading and per-object validation for SIDF."""

from __future__ import annotations

import json
import pathlib

from jsonschema import Draft202012Validator, FormatChecker

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCHEMA_PATH = ROOT / "schema" / "sidf-0.1.schema.json"


class SchemaStore:
    """Loads schema/sidf-0.1.schema.json and validates one object at a time.

    The top-level schema dispatches via ``oneOf`` over the 19 object types.
    Validating through that ``oneOf`` produces noisy errors, so when
    ``object_type`` names a known type we validate against that type's
    definition directly.
    """

    def __init__(self, path: pathlib.Path | str = SCHEMA_PATH):
        self.path = pathlib.Path(path)
        self.schema = json.loads(self.path.read_text())
        self.object_types = sorted(r["$ref"].rsplit("/", 1)[-1] for r in self.schema["oneOf"])
        self._top = Draft202012Validator(self.schema, format_checker=FormatChecker())
        self._by_type: dict[str, Draft202012Validator] = {}

    def validator_for(self, object_type: str) -> Draft202012Validator:
        if object_type not in self._by_type:
            scoped = {
                "$schema": self.schema["$schema"],
                "$defs": self.schema["$defs"],
                "$ref": f"#/$defs/{object_type}",
            }
            self._by_type[object_type] = Draft202012Validator(scoped, format_checker=FormatChecker())
        return self._by_type[object_type]

    def validate(self, document) -> list[str]:
        """Return a list of human-readable errors; empty means valid."""
        if not isinstance(document, dict):
            return ["(root): document must be a JSON object"]
        ot = document.get("object_type")
        if ot is None:
            return ["object_type: required"]
        if ot not in self.object_types:
            return [f"object_type: {ot!r} is not one of the {len(self.object_types)} SIDF object types"]
        validator = self.validator_for(ot)
        errors = []
        for err in sorted(validator.iter_errors(document), key=lambda e: list(e.path)):
            loc = "/".join(str(x) for x in err.path) or "(root)"
            errors.append(f"{loc}: {err.message}")
        return errors
