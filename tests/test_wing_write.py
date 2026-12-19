import pytest
from behringer_mixer import mixer_api

pytest_plugins = ("pytest_asyncio",)


def _wing_mixer_capturing_sends():
    mixer = mixer_api.create("WING", ip="192.168.1.1")
    sent = []

    async def fake_send(address, value):
        sent.append((address, value))

    async def fake_query(address):
        pass

    mixer.send = fake_send
    mixer.query = fake_query
    return mixer, sent


def test_wing_all_mix_faders_convert_to_db_on_write():
    """Every WING fader/send level takes 0..1 in the API but is written in dB."""
    mixer = mixer_api.create("WING", ip="192.168.1.1")
    missing = sorted(
        data["output"]
        for data in mixer._mappings.values()
        if data["output"].endswith("/mix_fader")
        and data.get("write_transform") != "fader_to_db"
    )
    assert missing == []


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "value, expected",
    [
        (0, "-90"),
        (0.25, "-30.0"),
        (0.5, "-10.0"),
        (0.75, "0.0"),
        (1, "10"),
    ],
)
async def test_wing_channel_send_level_written_as_db(value, expected):
    mixer, sent = _wing_mixer_capturing_sends()
    await mixer.set_value("/chsend/1/1/mix_fader", value)
    assert sent == [("/ch/1/send/1/lvl", expected)]
