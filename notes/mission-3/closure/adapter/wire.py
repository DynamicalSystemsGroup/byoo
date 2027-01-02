"""The adapters' check of a signed request (WP36-E5b; C-B5.21), never the core's.

Phase 3 proof, not the base (R-18 as 02:21 reads it).

Where a credential signs a digest of its request, the adapter checks that the digest is the request
received; on a mismatch it drops the credential, so identification is given none and refuses the call
credential not verified. The signature itself is the authority's (C-B4), unchanged. The digest travels
in the call's ``_meta`` as ``byoo/digest`` over MCP, and as ``BYOO_DIGEST`` on the command line.
"""

import hashlib
import json


def digest(name, arguments):
    """The SHA-256 of a call: its tool name and its arguments, as canonical JSON."""
    call = json.dumps({"name": name, "arguments": arguments or {}}, sort_keys=True)
    return hashlib.sha256(call.encode()).hexdigest()


def checked(credential, signed, name, arguments):
    """The credential, or none where it signs another request's digest."""
    return credential if signed is None or signed == digest(name, arguments) else ""
