# Copyright 2011-2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import logging
import socketserver
import threading
from typing import Any

from wazo_confgend.service import ConfgendService

logger = logging.getLogger(__name__)

REQUEST_MAX_SIZE = 65536


class RequestHandler(socketserver.BaseRequestHandler):
    server: ConfgendServer

    def handle(self) -> None:
        logger.info("connection established")
        try:
            self._answer()
        except ConnectionError as e:
            logger.info("connection lost: %s", e)

    def _answer(self) -> None:
        self.request.settimeout(self.server.request_timeout)
        try:
            # The client sends no delimiter and waits: reading more would block
            data = self.request.recv(REQUEST_MAX_SIZE)
        except TimeoutError:
            logger.info("connection closed: no request received")
            return
        self.request.settimeout(None)

        if not data:
            return

        logger.debug("data received bytes_count=%d", len(data))
        self.request.sendall(self.server.answer(data))


class ConfgendServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True
    request_queue_size = 50
    request_timeout = 10.0

    def __init__(self, address: tuple[str, int], service: ConfgendService) -> None:
        self._service = service
        self._generation_lock = threading.Lock()
        super().__init__(address, RequestHandler)

    def answer(self, data: bytes) -> bytes:
        with self._generation_lock:
            return self._service.handle_request(data)

    def handle_error(self, request: Any, client_address: Any) -> None:
        logger.exception("unexpected error while answering %s", client_address)
