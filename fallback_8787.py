#!/usr/bin/env python3
"""Compatibility launcher for the stdlib Atlas Flame API."""

import os
from http.server import ThreadingHTTPServer

from atlas_ai_8787 import Handler, bind_host, validate_server_config


if __name__ == "__main__":
    validate_server_config()
    port = int(os.getenv("ATLAS_API_PORT", "8787"))
    ThreadingHTTPServer((bind_host(), port), Handler).serve_forever()
