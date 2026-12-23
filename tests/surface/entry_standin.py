"""A stand-in for the MCP entry point in the tests of the settings: the settings alone, checked as the entry
point checks them, and refused as it refuses them (one line, `byoo_surface.mcp: <message>`, status 2).

The entry point itself comes in a later slice; these tests are written against the same names (`entry.main`,
`entry.parser`, `entry.REFUSED`, `entry.sdk.run_http`), so that they read alike once it is there."""

import sys
import types

from byoo_surface.mcp import settings

sdk = types.SimpleNamespace(run_http=lambda app, host, port: None)


class entry:
    REFUSED = 2
    sdk = sdk
    parser = staticmethod(settings.parser)

    @staticmethod
    def main(argv=None, environ=None, **_kw):
        try:
            settings.settings(argv, environ)
        except settings.SettingsError as exc:
            print(f"byoo_surface.mcp: {exc}", file=sys.stderr)
            return entry.REFUSED
        return 0
