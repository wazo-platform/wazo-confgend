# Copyright 2011-2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import logging

import twisted.python.failure
from twisted.internet.protocol import Protocol, ServerFactory

from wazo_confgend.service import ConfgendService

logger = logging.getLogger(__name__)


class Confgen(Protocol):
    factory: ConfgendFactory

    def connectionMade(self) -> None:
        logger.info("connection established")

    def connectionLost(self, reason: twisted.python.failure.Failure) -> None:
        logger.info("connection lost: %s", reason.getErrorMessage())
        super().connectionLost(reason=reason)

    def dataReceived(self, data: bytes) -> None:
        logger.debug("data received bytes_count=%d", len(data))

        try:
            response = self.factory.service.handle_request(data)
            if response:
                self.transport.write(response)
        finally:
            self.transport.loseConnection()


class ConfgendFactory(ServerFactory):
    protocol = Confgen

    def __init__(self, service: ConfgendService) -> None:
        self.service = service
