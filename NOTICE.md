# Third-party notices and provenance

## JSON Forms

The files in `schemas/` were copied without changes from
[eclipsesource/jsonforms](https://github.com/eclipsesource/jsonforms), tag
`v3.9.0`, commit `8a80d0599f3351655a1fd52efad649e09f5e8b82`, directory
`packages/vue-vuetify/dev/core/jsonschema/specification/`.

Credit belongs to EclipseSource and the JSON Forms contributors. The source
directory happens to live inside a Vue/Vuetify development package; its JSON
specifications can be consumed independently of that package.

The upstream root license identifies `Copyright (c) 2019 EclipseSource GmbH`.
The upstream package license identifies `Copyright (c) 2019 EclipseSource Munich`.
Both original MIT license files are retained verbatim:

- [JSONForms-MIT.txt](licenses/JSONForms-MIT.txt)
- [JSONForms-vue-vuetify-MIT.txt](licenses/JSONForms-vue-vuetify-MIT.txt)

## JSON Schema

`schemas/schema.json` is JSON Forms' bundled copy of the JSON Schema Draft 7
meta-schema. Credit belongs to the JSON Schema Specification Authors and
contributors. Its original project is
[json-schema-org/json-schema-spec](https://github.com/json-schema-org/json-schema-spec/tree/draft-07).

That project's Draft 7 README offers its source material under AFL or BSD.
This distribution uses the BSD option and retains the project's
[BSD notice](licenses/JSON-Schema-BSD-3-Clause.txt). The exact source of that
notice is recorded in `UPSTREAM.json`. This third-party notice remains applicable
to the bundled meta-schema alongside the project's MIT license.

## ProductiveHub

The strict profile in `profiles/` is original to this repository. It describes the
JSON Forms UI schema format and is not an upstream file.

The profile, repository organization, documentation, examples, and development checks are
Copyright (c) 2026 ProductiveHub contributors, licensed under MIT.

No upstream JavaScript implementation, renderer, or framework package is included.
This is an independent distribution and does not imply upstream affiliation or
endorsement. Preserve the applicable notices when redistributing the files.
