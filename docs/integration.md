# Integrating the form specifications

## Three separate documents

1. **Data schema:** a JSON Schema Draft 7 document describing your form's data.
2. **UI schema:** a document describing controls, layout, and rules.
3. **Data:** the actual values entered or loaded into the form.

The files under `schemas/` are meta-schemas: they describe the permitted shape
of schemas and rules. They are not the data schema for a particular application.

## Controls and layouts

| UI element | Properties to supply |
| --- | --- |
| `Control` | `type`, `scope`; optionally a string `label` |
| `Label` | `type`, `text` |
| `HorizontalLayout` | `type`, `elements` |
| `VerticalLayout` | `type`, `elements` |
| `Group` | `type`, `label`, `elements` |
| `Categorization` | `type`, `elements` containing categories |
| `Category` | `type`, `label`, `elements` |

Supply the listed properties even where upstream validation does not require
them. A `Category` is not accepted as a root UI schema. All these element types
allow an `options` object. Rules are allowed on these types except `Categorization`
in this snapshot.

A control's `scope` identifies a location in the **data schema**, for example
`#/properties/name`. It is not directly a pointer into the values document.
For ordinary object properties, an adapter maps that schema location to the
corresponding data property, such as `name` in `{"name": "Alex"}`. Array item
contexts and more complex references require explicit handling in the renderer.
The meta-schema checks the scope's syntax but cannot check that its target exists.

## Conditional rules

Attach a rule to a supported element:

```json
{
  "type": "Control",
  "scope": "#/properties/company",
  "rule": {
    "effect": "SHOW",
    "condition": {
      "scope": "#/properties/accountType",
      "schema": { "const": "business" }
    }
  }
}
```

The intended behavior is to show the company field when the account type is
`business`. Supported effect names are `SHOW`, `HIDE`, `ENABLE`, and `DISABLE`.
The schema also describes `LEAF` equality conditions and `AND`/`OR` compositions.

These JSON files validate rule structure; they do not implement evaluation.
Implementers must define how missing data, array contexts, multiple UI references
to a field, and renderer options behave. Do not infer complete runtime semantics
from the meta-schema alone. The conditional example uses a required discriminator
to avoid relying on unspecified missing-value behavior.

## Offline validation

Register all three files under their original `$id` values before compiling
`uischema.json`. Its reference to `rule.json` is an absolute URI, and `rule.json`
references the Draft 7 meta-schema. Loading only the UI schema leaves those
references unresolved.

Use any Draft 7 implementation with a configurable local schema registry.
[`tests/test_schemas.py`](../tests/test_schemas.py) demonstrates one using Python's
`jsonschema` and `referencing` packages. The registry explicitly rejects network
retrieval, including references that have not been registered.

The schemas' `errorMessage` annotations are preserved for fidelity. Validators
should ignore this extension or register it as an annotation. Their message text
can be stale; standard keywords, such as `required`, determine validity.

## Upstream limitations

This extraction deliberately keeps upstream behavior, including these gaps:

- `Label` and `Category` definitions do not declare their expected properties
  as required. For example, an empty object validates as a root UI schema through
  the `Label` branch. Authors should always supply the properties listed above.
- Control labels accept strings only, despite an error message mentioning
  boolean and object labels. This differs from broader JSON Forms runtime APIs.
- `AND` and `OR` child conditions reference a permissive base condition rather
  than recursively checking the full condition alternatives.
- `options` permits arbitrary properties. It does not make renderer-specific
  settings portable or enforce their meaning.
- Validation cannot prove that a scope resolves, evaluate a rule, or ensure a
  renderer implements an element. Rules also permit extension properties.

The [strict profile](../profiles/strict/v1/README.md) addresses the first four, except
that it accepts boolean control labels but not label objects.

The test suite records representative gaps so that future changes are deliberate.
Do not claim full JSON Forms runtime compatibility based on passing this suite.

## Versioning

The initial snapshot tracks JSON Forms `v3.9.0` and JSON Schema Draft 7.
`UPSTREAM.json` pins every imported schema to its source path and checksum.
The upstream `$id` values are identifiers, not ProductiveHub version URLs.

Pin a Git commit when consuming this repository. Proposed fixes or a stricter
portable profile should use separate, versioned identifiers and document changes
in accepted inputs. Do not silently edit the imported schemas or present their
modified behavior as an unchanged upstream extraction.
