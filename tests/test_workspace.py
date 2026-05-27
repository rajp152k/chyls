import pytest

from chyls.workspace import (
    apply_text_change,
    apply_text_changes,
    change_document,
    close_document,
    document,
    get_document,
    offset_to_position,
    open_document,
    position_to_offset,
    with_document,
)


def test_document_state_helpers_are_copy_on_write():
    original = {}
    state = with_document(original, document("file:///a.txt", "hello", "text", 1))

    assert original == {}
    assert get_document(state, "file:///a.txt")["text"] == "hello"


def test_open_change_and_close_document_from_lsp_params():
    state = open_document(
        {},
        {
            "textDocument": {
                "uri": "file:///a.txt",
                "languageId": "plaintext",
                "version": 1,
                "text": "hello\nworld",
            }
        },
    )

    state = change_document(
        state,
        {
            "textDocument": {"uri": "file:///a.txt", "version": 2},
            "contentChanges": [
                {
                    "range": {
                        "start": {"line": 1, "character": 0},
                        "end": {"line": 1, "character": 5},
                    },
                    "text": "chyls",
                }
            ],
        },
    )

    assert get_document(state, "file:///a.txt") == {
        "uri": "file:///a.txt",
        "languageId": "plaintext",
        "version": 2,
        "text": "hello\nchyls",
    }

    state = close_document(state, {"textDocument": {"uri": "file:///a.txt"}})
    assert get_document(state, "file:///a.txt") is None


def test_full_document_change_replaces_all_text():
    assert apply_text_changes("old", [{"text": "new"}]) == "new"


def test_position_offset_round_trip_for_python_string_indices():
    text = "ab\ncd\nef"
    position = {"line": 1, "character": 1}

    offset = position_to_offset(text, position)

    assert offset == 4
    assert offset_to_position(text, offset) == position


def test_apply_text_change_clamps_out_of_range_positions():
    assert (
        apply_text_change(
            "abc",
            {
                "range": {
                    "start": {"line": 9, "character": 0},
                    "end": {"line": 9, "character": 3},
                },
                "text": "!",
            },
        )
        == "abc!"
    )


def test_change_unknown_document_is_an_error():
    with pytest.raises(KeyError, match="document is not open"):
        change_document(
            {},
            {"textDocument": {"uri": "file:///missing"}, "contentChanges": [{"text": "x"}]},
        )
