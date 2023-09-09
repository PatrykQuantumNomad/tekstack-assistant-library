"""
Schema for validating and deserializing JSONL requests for the JSONL processing job.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""

from marshmallow import EXCLUDE, Schema, fields


class RequestJSONLSchema(Schema):
    """A class used to validate JSONL requests."""

    row_id = fields.Int(required=True)
    model = fields.Str(required=True)
    input = fields.Str(required=True)

    class Meta:  # type: ignore
        """Exclude unknown fields during deserialization."""

        unknown = EXCLUDE


class ResponseJSONLSchema(Schema):
    """A class used to validate JSON responses."""

    row_id = fields.Int(required=True)
    model = fields.Str(required=True)
    input = fields.Str(required=True)
    embedding = fields.List(fields.Float(), required=True)

    class Meta:  # type: ignore
        """Exclude unknown fields during deserialization."""

        unknown = EXCLUDE


class ResponseFailedJSONLSchema(Schema):
    """A class used to validate JSON failed responses."""

    row_id = fields.Int(required=True)
    model = fields.Str(required=True)
    input = fields.Str(required=True)
    error = fields.Str(required=True)

    class Meta:  # type: ignore
        """Exclude unknown fields during deserialization."""

        unknown = EXCLUDE
