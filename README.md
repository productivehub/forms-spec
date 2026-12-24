# Forms Spec

Framework-agnostic JSON specifications for describing forms: their data,
layout, controls, and conditional rules.

Extracted from [JSON Forms](https://github.com/eclipsesource/jsonforms) v3.9.0,
created by EclipseSource and the JSON Forms contributors. This independent
[ProductiveHub](https://github.com/productivehub) project makes the specifications
available on their own, without Vue, React, Angular, Vuetify, or the JSON Forms
JavaScript runtime.

**Plain JSON. No runtime dependencies. Usable from any language.**

## What's included

| File | Purpose |
| --- | --- |
| [schemas/uischema.json](schemas/uischema.json) | Controls, labels, layouts, groups, and categories |
| [schemas/rule.json](schemas/rule.json) | Conditional visibility and enablement rules |
| [schemas/schema.json](schemas/schema.json) | JSON Schema Draft 7 meta-schema for data schemas |
| [profiles/strict/v1/uischema.json](profiles/strict/v1/uischema.json) | Optional stricter UI schema for publishing forms ([guide](profiles/strict/v1/README.md)) |

The three files in `schemas/` are **byte-for-byte copies** of the upstream specifications.
Their original identifiers and validation behavior are preserved.
[UPSTREAM.json](UPSTREAM.json) records the source commit, paths, and SHA-256
checksums. This is a versioned extraction, not an automatically updated mirror.

## Describe a form

A form consists of a **data schema** and a **UI schema**. The data schema
describes values and constraints using JSON Schema:

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "properties": {
    "name": { "type": "string", "minLength": 1 },
    "age": { "type": "integer", "minimum": 0 }
  },
  "required": ["name"]
}
```

The UI schema describes how those fields are arranged:

```json
{
  "type": "VerticalLayout",
  "elements": [
    { "type": "Control", "scope": "#/properties/name", "label": "Name" },
    { "type": "Control", "scope": "#/properties/age", "label": "Age" }
  ]
}
```

The values remain a separate JSON document, such as
`{"name": "Alex", "age": 32}`. A renderer you choose or build interprets the
UI schema. These specifications do not render a form or evaluate its rules.

See the complete [basic](examples/basic) and
[conditional](examples/conditional) examples and the
[integration guide](docs/integration.md).

## Use the specifications

Copy `schemas/` into your project, retaining `LICENSE`, `NOTICE.md`, and
`licenses/` when redistributing. No package manager or JavaScript library is
required to consume the schemas.

Use a JSON Schema **Draft 7** validator in your language. Register the files in
its local schema registry using these identifiers:

| Schema identifier | Local file |
| --- | --- |
| `http://jsonforms.io/uischema` | `schemas/uischema.json` |
| `http://jsonforms.io/uischema/rule` | `schemas/rule.json` |
| `http://json-schema.org/draft-07/schema#` | `schemas/schema.json` |

Register the Draft 7 identifier both with and without its trailing `#` if your
validator does not normalize empty fragments. These URLs identify schemas;
validation can run entirely offline. Do not rely on fetching them over HTTP.

Validate your data schema against `schema.json`, your UI schema against
`uischema.json`, and your form's values against your own data schema. A standalone
rule can be validated against `rule.json`.

The upstream `errorMessage` keyword contains optional validator-specific messages.
A standards-compliant validator can ignore it; validators configured to reject
unknown keywords need to allow it as an annotation. No AJV plugin is required.

## Scope and compatibility

This repository preserves the particular v3.9.0 development meta-schemas linked
above. They are not a complete specification of every feature supported by the
JSON Forms runtime. For example, this UI meta-schema accepts only string control
labels, and some branches are permissive. Read the
[documented limitations](docs/integration.md#upstream-limitations) before building
a renderer or treating validation as a complete conformance check.

The separate [strict profile](profiles/strict/v1/README.md) closes the main gaps:
it rejects incomplete elements and unknown options, and accepts `i18n` keys and
hidden labels.

Renderer-specific `options` are allowed by the upstream schema. Their meanings
must be agreed by implementers; using them can reduce portability.

## Validate this repository

Python is used only for development checks; it is not a requirement for consumers.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m unittest discover -s tests -v
```

The checks validate the meta-schemas, local reference resolution, examples,
invalid inputs, upstream limitations, and snapshot checksums. The validation
suite itself uses no network access. GitHub Actions runs the same checks.

## Credit and license

The UI and rule schemas originate in
[EclipseSource's JSON Forms](https://github.com/eclipsesource/jsonforms/tree/v3.9.0/packages/vue-vuetify/dev/core/jsonschema/specification).
The data meta-schema originates in the
[JSON Schema project](https://json-schema.org/).
Thank you to both projects and their contributors for the foundations of this work.

This project is licensed under [MIT](LICENSE). Original JSON Forms MIT notices
are preserved. The bundled JSON Schema Draft 7 meta-schema also retains its
third-party BSD notice; see [NOTICE.md](NOTICE.md) and [licenses/](licenses/).
ProductiveHub's extraction is independent and is not endorsed by EclipseSource
or the JSON Schema project.
