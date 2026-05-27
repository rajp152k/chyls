import pytest

from chyls.workspace import (
    POSITION_ENCODING_UTF8,
    POSITION_ENCODING_UTF16,
    POSITION_ENCODING_UTF32,
    apply_text_change,
    apply_text_changes,
    change_document,
    close_document,
    document,
    encoded_length,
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


def test_position_offset_round_trip_for_ascii_text():
    text = "ab\ncd\nef"
    position = {"line": 1, "character": 1}

    offset = position_to_offset(text, position)

    assert offset == 4
    assert offset_to_position(text, offset) == position


def test_position_encoding_helpers_support_utf16_utf8_and_utf32():
    text = "a😀b"

    assert encoded_length(text, POSITION_ENCODING_UTF16) == 4
    assert encoded_length(text, POSITION_ENCODING_UTF8) == 6
    assert encoded_length(text, POSITION_ENCODING_UTF32) == 3
    assert position_to_offset(text, {"line": 0, "character": 3}, POSITION_ENCODING_UTF16) == 2
    assert position_to_offset(text, {"line": 0, "character": 5}, POSITION_ENCODING_UTF8) == 2
    assert position_to_offset(text, {"line": 0, "character": 2}, POSITION_ENCODING_UTF32) == 2
    assert offset_to_position(text, 2, POSITION_ENCODING_UTF16) == {"line": 0, "character": 3}
    assert offset_to_position(text, 2, POSITION_ENCODING_UTF8) == {"line": 0, "character": 5}
    assert offset_to_position(text, 2, POSITION_ENCODING_UTF32) == {"line": 0, "character": 2}


def test_apply_text_change_uses_negotiated_position_encoding():
    assert (
        apply_text_change(
            "a😀b",
            {
                "range": {
                    "start": {"line": 0, "character": 1},
                    "end": {"line": 0, "character": 3},
                },
                "text": "!",
            },
            POSITION_ENCODING_UTF16,
        )
        == "a!b"
    )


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
