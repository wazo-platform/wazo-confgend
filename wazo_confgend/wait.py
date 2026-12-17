# Copyright 2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import socket
import sys
import time

from wazo_confgend.config import load as load_config

TIMEOUT = 60
INTERVAL = 0.5


def wait_for_port(host: str, port: int, timeout: float, interval: float) -> bool:
    end_time = time.monotonic() + timeout
    while time.monotonic() < end_time:
        try:
            with socket.create_connection((host, port), timeout=interval):
                return True
        except OSError:
            time.sleep(interval)
    return False


def main() -> None:
    config = load_config()
    host = config['listen_address'] or '127.0.0.1'
    port = config['listen_port']

    if not wait_for_port(host, port, TIMEOUT, INTERVAL):
        sys.exit(f'Could not connect to wazo-confgend on {host}:{port}')


if __name__ == '__main__':
    main()
