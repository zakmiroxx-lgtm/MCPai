import io
import struct

import pytest

from bridge.native_messaging import read_message, write_message


def test_roundtrip() -> None:
    stream = io.BytesIO()
    message = {"type": "chat", "text": "Привет"}
    write_message(stream, message)
    stream.seek(0)
    assert read_message(stream) == message


def test_eof() -> None:
    assert read_message(io.BytesIO(b"")) is None


def test_incomplete_header() -> None:
    with pytest.raises(ValueError, match="header"):
        read_message(io.BytesIO(b"\x01"))


def test_message_too_large() -> None:
    stream = io.BytesIO(struct.pack("<I", 1_000_001))
    with pytest.raises(ValueError, match="too large"):
        read_message(stream)
