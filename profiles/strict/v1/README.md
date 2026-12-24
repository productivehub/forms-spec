# Strict UI schema profile, v1

[`uischema.json`](uischema.json) is a closed UI schema for checking forms before
they are published. It is separate from the unmodified upstream files in
[`schemas/`](../../../schemas) and has its own identifier:

`https://github.com/productivehub/forms-spec/profiles/strict/v1/uischema.json`

Register it together with `schemas/schema.json`; it needs no other file. As with the
upstream schemas, the identifier is not a download URL.

## Differences from the upstream snapshot

| Case | Upstream snapshot | Strict profile |
| --- | --- | --- |
| Empty element, `Label` without `text`, `Category` without `label` or `elements` | Accepted | Rejected |
| Unknown `options`, such as `mutli` | Accepted | Rejected |
| Malformed conditions inside `AND` / `OR` | Accepted | Rejected |
| Unknown rule and condition properties | Accepted | Rejected |
| Scope with an empty property name, `#/properties/` | Accepted | Rejected |
| `i18n` on `Control`, `Label`, `Group`, and `Category` | Rejected | Accepted |
| `"label": false` on a `Control` | Rejected | Accepted |

The last two are part of the JSON Forms v3.9.0 types, so **a document that passes this
profile can fail the upstream snapshot**. Validate against one or the other, not both.

This profile does not cover everything JSON Forms can do. It leaves out nested
`Categorization`, rules on `Categorization`, label objects, `READONLY` / `WRITABLE`
effects, function-based conditions, and renderer-specific date and time formats.

## Labels and translations

- `label` overrides the data schema `title`. `false` hides it, but renderers should
  still give the input an accessible name, for example from `title`.
- `i18n` is a base key. JSON Forms appends suffixes such as `.label` and
  `.description`. Storing the translations is up to the application.

## Options

`Control` accepts these JSON Forms options. Support varies by renderer set.

| Option | Value |
| --- | --- |
| `multi`, `readonly`, `slider`, `toggle`, `autocomplete`, `trim`, `restrict`, `focus` | Boolean |
| `showUnfocusedDescription`, `hideRequiredAsterisk`, `hideEmptyOption` | Boolean |
| `showSortButtons`, `disableAdd`, `disableRemove` | Boolean |
| `format` | `radio`, `date`, `time`, `date-time` |
| `orientation` | `horizontal`, `vertical` |
| `placeholder`, `elementLabelProp` | String |
| `detail` | `DEFAULT`, `GENERATED`, `REGISTERED`, or a UI element |
| `widget` | See below |

`Categorization` accepts `variant: "stepper"` and `showNavButtons`.

Any element also accepts vendor options named `x-<vendor>-<name>`, such as
`x-acme-theme`. Their values are not checked.

## Widgets

`options.widget` describes inputs that a plain text box or checkbox cannot represent.
Widgets are defined by this profile; they are **not a JSON Forms feature**.

| Widget | Settings | Suggested data schema |
| --- | --- | --- |
| `file` | `accept` (media types or extensions), `maxBytes` | String holding a file reference, `minLength: 1` |
| `signature` | None | String holding a signature reference, `minLength: 1` |
| `terms` | `documentId` and `version` (required), `requireScroll` | Boolean with `const: true` |

```json
{
  "type": "Control",
  "scope": "#/properties/acceptTerms",
  "options": {
    "widget": {
      "type": "terms",
      "documentId": "participation-terms",
      "version": 3,
      "requireScroll": true
    }
  }
}
```

**A renderer that does not implement a widget must refuse the form.** Stock JSON Forms
renderers ignore `widget`: they show a text box for a file or signature, and a checkbox
without the terms.

- Upload files separately and store only a reference in the form data. The server must
  check that the reference exists, belongs to the submitter, and meets `accept` and
  `maxBytes`.
- `terms` must show the exact document version and must not be ticked in advance.
  `requireScroll` must also work by keyboard, and with text too short to scroll.
- This profile does not make a signature or consent legally valid. The application is
  responsible for the evidence it records.

## What still needs code

Passing this profile does not prove that a scope exists in the data schema, that a
widget is attached to a suitable property, or that a renderer supports every option.
Check these when a form is published.

A rule only changes the UI. Hiding a control does not make its property optional, so
express conditional requirements in the data schema too, with `if` / `then`.

See the complete [example](example).
