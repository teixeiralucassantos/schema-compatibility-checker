import pytest

from schema_compat.checker import FieldSchema, check_backward_compatibility


def test_identical_schemas_are_compatible():
    fields = [FieldSchema(name="id", type_name="string")]
    result = check_backward_compatibility(fields, fields)
    assert result.is_compatible is True


def test_removing_a_field_is_compatible():
    old_fields = [FieldSchema(name="id", type_name="string"), FieldSchema(name="legado", type_name="string")]
    new_fields = [FieldSchema(name="id", type_name="string")]
    result = check_backward_compatibility(old_fields, new_fields)
    assert result.is_compatible is True


def test_adding_a_field_with_default_is_compatible():
    old_fields = [FieldSchema(name="id", type_name="string")]
    new_fields = [
        FieldSchema(name="id", type_name="string"),
        FieldSchema(name="ativo", type_name="boolean", required=True, default=True),
    ]
    result = check_backward_compatibility(old_fields, new_fields)
    assert result.is_compatible is True


def test_adding_a_required_field_without_default_is_incompatible():
    old_fields = [FieldSchema(name="id", type_name="string")]
    new_fields = [
        FieldSchema(name="id", type_name="string"),
        FieldSchema(name="ativo", type_name="boolean", required=True, default=None),
    ]
    result = check_backward_compatibility(old_fields, new_fields)
    assert result.is_compatible is False
    assert "ativo" in result.violations[0]


def test_adding_an_optional_field_without_default_is_compatible():
    old_fields = [FieldSchema(name="id", type_name="string")]
    new_fields = [
        FieldSchema(name="id", type_name="string"),
        FieldSchema(name="apelido", type_name="string", required=False, default=None),
    ]
    result = check_backward_compatibility(old_fields, new_fields)
    assert result.is_compatible is True


def test_changing_field_type_is_incompatible():
    old_fields = [FieldSchema(name="idade", type_name="string")]
    new_fields = [FieldSchema(name="idade", type_name="integer")]
    result = check_backward_compatibility(old_fields, new_fields)
    assert result.is_compatible is False
    assert "idade" in result.violations[0]


def test_changing_optional_to_required_without_default_is_incompatible():
    old_fields = [FieldSchema(name="email", type_name="string", required=False)]
    new_fields = [FieldSchema(name="email", type_name="string", required=True, default=None)]
    result = check_backward_compatibility(old_fields, new_fields)
    assert result.is_compatible is False


def test_changing_optional_to_required_with_default_is_compatible():
    old_fields = [FieldSchema(name="email", type_name="string", required=False)]
    new_fields = [FieldSchema(name="email", type_name="string", required=True, default="desconhecido@exemplo.com")]
    result = check_backward_compatibility(old_fields, new_fields)
    assert result.is_compatible is True


def test_multiple_violations_are_all_reported():
    old_fields = [FieldSchema(name="a", type_name="string")]
    new_fields = [
        FieldSchema(name="a", type_name="integer"),  # mudanca de tipo
        FieldSchema(name="b", type_name="string", required=True, default=None),  # campo novo sem default
    ]
    result = check_backward_compatibility(old_fields, new_fields)
    assert result.is_compatible is False
    assert len(result.violations) == 2


def test_empty_schemas_are_compatible():
    result = check_backward_compatibility([], [])
    assert result.is_compatible is True


def test_required_staying_required_with_same_type_is_compatible():
    old_fields = [FieldSchema(name="id", type_name="string", required=True)]
    new_fields = [FieldSchema(name="id", type_name="string", required=True)]
    result = check_backward_compatibility(old_fields, new_fields)
    assert result.is_compatible is True
