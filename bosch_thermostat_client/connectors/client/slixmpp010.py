from slixmpp import ClientXMPP


class BoschClientXMPP(ClientXMPP):

    def __init__(self, jid, password, ssl_context=None, **kwargs):
        ClientXMPP.__init__(self, jid=jid, password=password, ssl_context=ssl_context, **kwargs)

    def connect(self, host=None, port=None, plaintext=False):
        """Connect to the Bosch cloud with TLS, or to a local server without it.

        ``plaintext`` is meant for a server on the local network (for example
        a proxy the gateway is redirected to). Messages to the gateway stay
        AES-encrypted end to end either way.
        """
        if plaintext:
            self.enable_direct_tls = False
            self.enable_starttls = False
            self.force_starttls = False
            self.enable_plaintext = True
            self.plugin["feature_mechanisms"].unencrypted_plain = True
        else:
            self.enable_direct_tls = True
            self.enable_starttls = True
            self.force_starttls = True
        return super().connect(host=host, port=port)
