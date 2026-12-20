"""Minimal, network-free JSON Schema subset validator.

Supported keywords are listed in SUPPORTED. A schema using anything else fails
loudly instead of being silently ignored, so a schema can never look stricter
than the validator actually is. Remote references are never resolved.
"""
from __future__ import annotations

import datetime as dt
import urllib.parse
import re
from collections.abc import Hashable
from typing import assert_never

type JsonValue = None | bool | int | float | str | list[JsonValue] | dict[str, JsonValue]

SUPPORTED = {'$schema', '$id', 'title', 'description', 'type', 'properties', 'required',
             'additionalProperties', 'items', 'enum', 'const', 'pattern', 'minLength', 'maxLength',
             'minItems', 'uniqueItems', 'minimum', 'anyOf', 'format', '$defs', '$ref'}
TYPES = {'object': dict, 'array': list, 'string': str, 'boolean': bool, 'null': type(None)}


def _https_uri_ok(value: str) -> bool:
    if not re.fullmatch(r'https://[^\s/@]+(/[^\s]*)?', value):
        return False
    try:
        parsed = urllib.parse.urlsplit(value)
        if not parsed.hostname:
            return False
        port = parsed.port
    except ValueError:
        return False
    if '[' in parsed.netloc or ']' in parsed.netloc:
        if not re.fullmatch(r'\[[^\[\]]+\](?::[0-9]+)?', parsed.netloc):
            return False
    return port is not None or not parsed.netloc.endswith(':')


def unsupported_keywords(schema, at='schema'):
    problems = []
    if isinstance(schema, dict):
        for key, value in schema.items():
            if key not in SUPPORTED:
                problems.append(f'{at}: unsupported schema keyword {key}')
            if key in ('properties', '$defs'):
                for name, sub in value.items():
                    problems += unsupported_keywords(sub, f'{at}.{key}.{name}')
            elif key in ('items', 'additionalProperties') and isinstance(value, dict):
                problems += unsupported_keywords(value, f'{at}.{key}')
            elif key == 'anyOf':
                for n, sub in enumerate(value):
                    problems += unsupported_keywords(sub, f'{at}.anyOf[{n}]')
            elif key == '$ref' and not str(value).startswith('#/$defs/'):
                problems.append(f'{at}: only local #/$defs references are allowed')
    return problems


def _type_ok(value, expected):
    if expected == 'integer':
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == 'number':
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    return isinstance(value, TYPES[expected])


def _equality_key(value: JsonValue) -> Hashable:
    """Preserve JSON types and represented numbers while ignoring object member order."""
    match value:
        case None:
            return ('null',)
        case bool():
            return ('boolean', value)
        case int() | float():
            return ('number', value)
        case str():
            return ('string', value)
        case list():
            return ('array', tuple(_equality_key(item) for item in value))
        case dict():
            return ('object', frozenset((key, _equality_key(item)) for key, item in value.items()))
        case unexpected:
            assert_never(unexpected)


def errors(value, schema, at='$', root=None):
    root = root if root is not None else schema
    seen_references = set()
    while '$ref' in schema:
        reference = schema['$ref']
        if not isinstance(reference, str) or not re.fullmatch(r'#/\$defs/[A-Za-z0-9._-]+', reference):
            return [f'{at}: only local #/$defs/name references are allowed']
        if reference in seen_references:
            return [f'{at}: cyclic local reference {reference}']
        seen_references.add(reference)
        definitions = root.get('$defs', {})
        target = definitions.get(reference.removeprefix('#/$defs/')) if isinstance(definitions, dict) else None
        if not isinstance(target, dict):
            return [f'{at}: unresolved local reference {reference}']
        schema = target
    out = []
    if 'anyOf' in schema:
        if not any(not errors(value, sub, at, root) for sub in schema['anyOf']):
            out.append(f'{at}: does not match any allowed shape')
        return out
    expected = schema.get('type')
    if expected is not None:
        options = expected if isinstance(expected, list) else [expected]
        if not any(_type_ok(value, t) for t in options):
            return [f'{at}: expected {"/".join(options)}']
    if 'const' in schema and _equality_key(value) != _equality_key(schema['const']):
        out.append(f'{at}: must equal {schema["const"]!r}')
    if 'enum' in schema and _equality_key(value) not in {_equality_key(item) for item in schema['enum']}:
        out.append(f'{at}: {value!r} is not an allowed value')
    if isinstance(value, str):
        if len(value) < schema.get('minLength', 0):
            out.append(f'{at}: shorter than {schema["minLength"]}')
        if 'maxLength' in schema and len(value) > schema['maxLength']:
            out.append(f'{at}: longer than {schema["maxLength"]}')
        if 'pattern' in schema and not re.fullmatch(schema['pattern'], value):
            out.append(f'{at}: does not match {schema["pattern"]}')
        if schema.get('format') == 'date':
            # fromisoformat also accepts week dates and infers Monday if the day is missing.
            try:
                valid_date = dt.date.fromisoformat(value).isoformat() == value
            except ValueError:
                valid_date = False
            if not valid_date:
                out.append(f'{at}: expected a calendar date in YYYY-MM-DD format')
        if schema.get('format') == 'uri' and not _https_uri_ok(value):
            out.append(f'{at}: not an https URL without credentials')
    if isinstance(value, (int, float)) and not isinstance(value, bool) and 'minimum' in schema and value < schema['minimum']:
        out.append(f'{at}: below minimum {schema["minimum"]}')
    if isinstance(value, list):
        if len(value) < schema.get('minItems', 0):
            out.append(f'{at}: fewer than {schema["minItems"]} items')
        if schema.get('uniqueItems'):
            seen = [_equality_key(item) for item in value]
            if len(seen) != len(set(seen)):
                out.append(f'{at}: items are not unique')
        if isinstance(schema.get('items'), dict):
            for n, item in enumerate(value):
                out += errors(item, schema['items'], f'{at}[{n}]', root)
    if isinstance(value, dict):
        props = schema.get('properties', {})
        for key in schema.get('required', []):
            if key not in value:
                out.append(f'{at}: missing required {key}')
        for key, item in value.items():
            if key in props:
                out += errors(item, props[key], f'{at}.{key}', root)
            elif schema.get('additionalProperties') is False:
                out.append(f'{at}: unexpected property {key}')
            elif isinstance(schema.get('additionalProperties'), dict):
                out += errors(item, schema['additionalProperties'], f'{at}.{key}', root)
    return out
