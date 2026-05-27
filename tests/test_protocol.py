from chyls.protocol import (
    DIAGNOSTIC_SEVERITY_WARNING,
    POSITION_ENCODING_UTF8,
    TEXT_DOCUMENT_SYNC_INCREMENTAL,
    completion_options,
    diagnostic,
    position,
    position_encoding_capability,
    publish_diagnostics,
    range,
    text_document_sync,
)


def test_position_encoding_capability_helper():
    assert position_encoding_capability(POSITION_ENCODING_UTF8) == {"positionEncoding": "utf-8"}


def test_position_and_range_helpers():
    assert position(1, 2) == {"line": 1, "character": 2}
    assert range(1, 2, 3, 4) == {
        "start": {"line": 1, "character": 2},
        "end": {"line": 3, "character": 4},
    }


def test_capability_helpers_are_plain_data():
    assert text_document_sync() == {"openClose": True, "change": TEXT_DOCUMENT_SYNC_INCREMENTAL}
    assert completion_options(trigger_characters=["."]) == {
        "resolveProvider": False,
        "triggerCharacters": ["."],
    }


def test_diagnostic_and_publish_diagnostics_notification():
    item = diagnostic("watch this", range(0, 0, 0, 4), severity=DIAGNOSTIC_SEVERITY_WARNING)

    assert publish_diagnostics("file:///a", [item], version=3) == {
        "jsonrpc": "2.0",
        "method": "textDocument/publishDiagnostics",
        "params": {"uri": "file:///a", "version": 3, "diagnostics": [item]},
    }
