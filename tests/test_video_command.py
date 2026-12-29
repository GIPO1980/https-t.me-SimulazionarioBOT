from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock

from video_disclaimer import DISCLAIMER_MASTER, video_cmd


def test_video_command_sends_official_master_bytes_unchanged(monkeypatch, tmp_path):
    master = tmp_path / "official-master.mp4"
    expected = b"official video master bytes"
    master.write_bytes(expected)
    monkeypatch.setattr("video_disclaimer.DISCLAIMER_MASTER", master)

    captured = {}

    async def capture_video(video, **kwargs):
        captured["bytes"] = video.read()
        captured["kwargs"] = kwargs

    reply_video = AsyncMock(side_effect=capture_video)
    update = SimpleNamespace(
        effective_message=SimpleNamespace(
            reply_video=reply_video,
            reply_text=AsyncMock(),
        )
    )

    import asyncio
    asyncio.run(video_cmd(update, None))

    reply_video.assert_awaited_once()
    assert captured["bytes"] == expected
    assert captured["kwargs"] == {"supports_streaming": True}
    update.effective_message.reply_text.assert_not_awaited()


def test_video_command_fails_closed_when_master_is_missing(monkeypatch, tmp_path):
    missing = tmp_path / "missing-master.mp4"
    monkeypatch.setattr("video_disclaimer.DISCLAIMER_MASTER", missing)

    reply_text = AsyncMock()
    reply_video = AsyncMock()
    update = SimpleNamespace(
        effective_message=SimpleNamespace(
            reply_text=reply_text,
            reply_video=reply_video,
        )
    )

    import asyncio
    asyncio.run(video_cmd(update, None))

    reply_text.assert_awaited_once()
    assert "non disponibile" in reply_text.await_args.args[0]
    reply_video.assert_not_awaited()


def test_video_master_path_is_the_canonical_360p_asset():
    assert DISCLAIMER_MASTER.as_posix().endswith(
        "media/videos/intro/disclaimer/disclaimer_laboratorio_definitivo_360p.mp4"
    )


def test_video_is_listed_in_help_and_registered():
    source = (Path(__file__).resolve().parents[1] / "telegram_bot.py").read_text(encoding="utf-8")
    assert '"/video — invia il master audiovisivo ufficiale integrale in 360p\\n"' in source
    assert 'CommandHandler("video",video_cmd)' in source
