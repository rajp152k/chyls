from io import BytesIO

import pytest

from chyls import spec
from chyls.server import make_server
from chyls.stdio import decode_frame, encode_message, read_message, serve, write_message


def _decode_all_frames(data: bytes):
    stream = BytesIO(data)
    messages = []
    while True:
        message = read_message(stream)
        if message is None:
            return messages
        messages.append(message)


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


def test_serve_reads_framed_messages_and_writes_responses():
    def ping(event):
        return {"pong": event["params"]}

    server = make_server("stdio", "1.0.0", spec.registry(spec.request("ping", "ping")), {"ping": ping})
    input_stream = BytesIO(
        encode_message({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
        + encode_message({"jsonrpc": "2.0", "id": 2, "method": "ping", "params": {"x": 1}})
    )
    output_stream = BytesIO()

    final_server = serve(server, input_stream, output_stream)

    messages = _decode_all_frames(output_stream.getvalue())
    assert messages[0]["result"]["serverInfo"] == {"name": "stdio", "version": "1.0.0"}
    assert messages[1] == {"jsonrpc": "2.0", "id": 2, "result": {"pong": {"x": 1}}}
    assert final_server["state"]["lifecycle"]["shutdown"] is False
