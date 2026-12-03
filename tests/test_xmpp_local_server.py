"""Optional local XMPP server (no TLS) instead of the Bosch cloud."""

from unittest.mock import patch

import pytest
from slixmpp import ClientXMPP

from bosch_thermostat_client.connectors.client.slixmpp010 import BoschClientXMPP
from bosch_thermostat_client.connectors.xmpp import parse_xmpp_server
from bosch_thermostat_client.gateway.nefit import NefitGateway


@pytest.mark.parametrize(
    "value, expected",
    [
        (None, None),
        ("", None),
        ("  ", None),
        ("192.168.1.10", ("192.168.1.10", 5222)),
        ("proxy.lan:5223", ("proxy.lan", 5223)),
        (" 10.0.0.2:5222 ", ("10.0.0.2", 5222)),
    ],
)
def test_parse_xmpp_server(value, expected):
    assert parse_xmpp_server(value) == expected


def make_gateway(**kwargs):
    return NefitGateway(host="123456789", access_token="abcd-efgh-ijkl",
                        access_key="0" * 64, **kwargs)


def test_cloud_by_default():
    assert make_gateway()._connector._server is None


def test_local_server_is_passed_to_the_connector():
    assert make_gateway(xmpp_server="192.168.1.10:5222")._connector._server == (
        "192.168.1.10",
        5222,
    )


def test_cloud_connection_forces_tls():
    client = BoschClientXMPP("a@b", "pw")
    with patch.object(ClientXMPP, "connect") as connect:
        client.connect()
    connect.assert_called_once_with(host=None, port=None)
    assert client.force_starttls and client.enable_starttls
    assert not client.plugin["feature_mechanisms"].unencrypted_plain


def test_local_connection_is_plaintext():
    client = BoschClientXMPP("a@b", "pw")
    with patch.object(ClientXMPP, "connect") as connect:
        client.connect("192.168.1.10", 5222, plaintext=True)
    connect.assert_called_once_with(host="192.168.1.10", port=5222)
    assert not client.force_starttls and not client.enable_starttls
    assert not client.enable_direct_tls
    assert client.plugin["feature_mechanisms"].unencrypted_plain
