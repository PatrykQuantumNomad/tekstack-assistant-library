from _typeshed import Incomplete
from marshmallow import EXCLUDE, Schema

class RequestJSONLSchema(Schema):
    row_id: Incomplete
    model: Incomplete
    input: Incomplete
    name: Incomplete
    chunk_id: Incomplete
    class Meta:
        unknown = EXCLUDE

class ResponseJSONLSchema(Schema):
    row_id: Incomplete
    model: Incomplete
    input: Incomplete
    name: Incomplete
    chunk_id: Incomplete
    embedding: Incomplete
    class Meta:
        unknown = EXCLUDE

class ResponseFailedJSONLSchema(Schema):
    row_id: Incomplete
    model: Incomplete
    input: Incomplete
    name: Incomplete
    chunk_id: Incomplete
    error: Incomplete
    class Meta:
        unknown = EXCLUDE
