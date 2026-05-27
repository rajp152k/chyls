from io import BytesIO

import pytest

from chyls.stdio import decode_frame, encode_message, read_message, write_message


def test_encode_decode_frame_round_trips_utf8_payload():
    message = {"jsonrpc": "2.0", "id": 1, "result": {"letter": "λ"}}

    assert decode_frame(encode_message(message)) == message


def test_read_and_write_message_round_trip():
    stream = BytesIO()
    message = {"jsonrpc": "2.0", "method": "initialized", "params": {}}

    write_message(stream, message)
    stream.seek(0)

    assert read_message(stream) == message


def test_decode_frame_rejects_missing_header_separator():
    with pytest.raises(ValueError, match="separator"):
        decode_frame(b"Content-Length: 2\r\n{}")
