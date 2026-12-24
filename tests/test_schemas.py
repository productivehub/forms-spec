"""Validate the extracted specifications and examples with an offline registry."""

import hashlib
import json
import unittest
from pathlib import Path

from jsonschema import Draft7Validator
from referencing import Registry, Resource
from referencing.exceptions import NoSuchResource
from referencing.jsonschema import DRAFT7


ROOT = Path(__file__).resolve().parents[1]


def read_json(path):
    return json.loads((ROOT / path).read_text())


def reject_retrieval(uri):
    raise NoSuchResource(ref=uri)


SCHEMAS = {
    name: read_json(f"schemas/{name}.json")
    for name in ("schema", "rule", "uischema")
}
REGISTRY = Registry(retrieve=reject_retrieval)
for schema in SCHEMAS.values():
    resource = Resource.from_contents(schema, default_specification=DRAFT7)
    # Register both spellings of the empty fragment explicitly.
    for uri in {schema["$id"], schema["$id"].rstrip("#")}:
        REGISTRY = REGISTRY.with_resource(uri, resource)
REGISTRY = REGISTRY.crawl()


class SpecificationTests(unittest.TestCase):
    def validator(self, name):
        return Draft7Validator(SCHEMAS[name], registry=REGISTRY)

    def test_snapshot_integrity(self):
        manifest = read_json("UPSTREAM.json")
        self.assertEqual(
            set(manifest["files"]),
            {str(path.relative_to(ROOT)) for path in (ROOT / "schemas").glob("*.json")},
        )
        for path, source in manifest["files"].items():
            with self.subTest(path=path):
                self.assertFalse(source["modified"])
                self.assertEqual(
                    hashlib.sha256((ROOT / path).read_bytes()).hexdigest(),
                    source["sha256"],
                )

    def test_meta_schemas_are_valid_draft7(self):
        for name, schema in SCHEMAS.items():
            with self.subTest(name=name):
                Draft7Validator.check_schema(schema)
                self.validator("schema").validate(schema)

    def test_every_reference_resolves_locally(self):
        def visit(resource, resolver):
            value = resource.contents
            if isinstance(value, dict) and "$ref" in value:
                resolver.lookup(value["$ref"])
            for child in resource.subresources():
                visit(child, resolver.in_subresource(child))

        for name, schema in SCHEMAS.items():
            with self.subTest(name=name):
                visit(
                    Resource.from_contents(schema, default_specification=DRAFT7),
                    REGISTRY.resolver(schema["$id"].rstrip("#")),
                )

    def test_unregistered_resources_cannot_use_network(self):
        with self.assertRaises(NoSuchResource):
            REGISTRY.get_or_retrieve("https://example.invalid/unregistered.json")

    def test_examples(self):
        directories = sorted((ROOT / "examples").iterdir())
        self.assertTrue(directories)
        for directory in directories:
            with self.subTest(example=directory.name):
                schema = json.loads((directory / "schema.json").read_text())
                ui = json.loads((directory / "uischema.json").read_text())
                data = json.loads((directory / "data.json").read_text())
                self.validator("schema").validate(schema)
                self.validator("uischema").validate(ui)
                Draft7Validator(schema, registry=REGISTRY).validate(data)

    def test_all_supported_elements(self):
        control = {"type": "Control", "scope": "#/properties/name"}
        category = {"type": "Category", "label": "Profile", "elements": [control]}
        examples = [
            control,
            {"type": "Label", "text": "Profile"},
            {"type": "HorizontalLayout", "elements": [control]},
            {"type": "VerticalLayout", "elements": [control]},
            {"type": "Group", "label": "Profile", "elements": [control]},
            {"type": "Categorization", "elements": [category]},
        ]
        for element in examples:
            with self.subTest(type=element["type"]):
                self.validator("uischema").validate(element)

    def test_rules_and_nested_ui_rule_reference(self):
        leaf = {"type": "LEAF", "scope": "#/properties/enabled", "expectedValue": True}
        conditions = [
            leaf,
            {"scope": "#/properties/enabled", "schema": {"const": True}},
            {"type": "AND", "conditions": [leaf]},
            {"type": "OR", "conditions": [leaf]},
        ]
        for effect in ("SHOW", "HIDE", "ENABLE", "DISABLE"):
            for condition in conditions:
                with self.subTest(effect=effect, condition=condition):
                    rule = {"effect": effect, "condition": condition}
                    self.validator("rule").validate(rule)
                    self.validator("uischema").validate({
                        "type": "Control", "scope": "#/properties/name", "rule": rule,
                    })

    def test_invalid_ui_documents(self):
        cases = [
            {"type": "Unknown"},
            {"type": "Control"},
            {"type": "Control", "scope": "name"},
            {"type": "Control", "scope": "#/properties/name", "label": False},
            {"type": "VerticalLayout", "elements": "not an array"},
            {"type": "VerticalLayout", "elements": [{"type": "Control"}]},
            {"type": "Group", "elements": []},
            {"type": "Category", "label": "Root", "elements": []},
            {"type": "Control", "scope": "#/properties/name", "rule": {
                "effect": "UNKNOWN", "condition": {"scope": "#", "schema": True},
            }},
        ]
        for document in cases:
            with self.subTest(document=document):
                self.assertFalse(self.validator("uischema").is_valid(document))

    def test_invalid_rules(self):
        cases = [
            {},
            {"effect": "SHOW"},
            {"effect": "UNKNOWN", "condition": {"scope": "#", "schema": True}},
            {"effect": "SHOW", "condition": {"schema": True}},
            {"effect": "SHOW", "condition": {"scope": "#", "schema": {"type": 42}}},
            {"effect": "SHOW", "condition": {"type": "LEAF", "scope": "#"}},
        ]
        for document in cases:
            with self.subTest(document=document):
                self.assertFalse(self.validator("rule").is_valid(document))

    def test_example_data_constraints(self):
        basic = Draft7Validator(read_json("examples/basic/schema.json"), registry=REGISTRY)
        self.assertFalse(basic.is_valid({"age": 32}))
        self.assertFalse(basic.is_valid({"name": "Alex", "age": -1}))
        conditional = Draft7Validator(
            read_json("examples/conditional/schema.json"), registry=REGISTRY,
        )
        self.assertTrue(conditional.is_valid({"accountType": "personal"}))
        self.assertFalse(conditional.is_valid({"accountType": "business"}))
        self.assertFalse(conditional.is_valid({"accountType": "business", "company": ""}))

    def test_documented_upstream_gaps(self):
        # Preserve and expose these gaps rather than silently tightening the snapshot.
        self.assertTrue(self.validator("uischema").is_valid({}))
        self.assertTrue(self.validator("uischema").is_valid({"type": "Label"}))
        self.assertTrue(self.validator("uischema").is_valid({
            "type": "Categorization", "elements": [{}],
        }))
        self.assertTrue(self.validator("rule").is_valid({
            "effect": "SHOW", "condition": {"type": "AND", "conditions": [{}]},
        }))


if __name__ == "__main__":
    unittest.main()
