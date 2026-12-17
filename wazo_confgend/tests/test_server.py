# Copyright 2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import socket
import struct
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import Mock

from hamcrest import assert_that, equal_to

from ..server import ConfgendServer

TIMEOUT = 5


class TestConfgendServer(unittest.TestCase):
    def setUp(self):
        self.service = Mock()
        self.service.handle_request.return_value = b'some content'
        self.server = ConfgendServer(('127.0.0.1', 0), self.service)
        self.addCleanup(self.server.server_close)
        thread = threading.Thread(target=self.server.serve_forever, args=(0.01,))
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(self.server.shutdown)

    def connect(self):
        return socket.create_connection(self.server.server_address, timeout=TIMEOUT)

    def request(self, data=b'resource/filename.conf'):
        with self.connect() as connection:
            connection.sendall(data)
            return self.read(connection)

    def read(self, connection):
        with connection.makefile('rb') as response:
            return response.read()

    def test_that_the_response_is_sent(self):
        assert_that(self.request(), equal_to(b'some content'))
        self.service.handle_request.assert_called_once_with(b'resource/filename.conf')

    def test_that_an_error_closes_the_connection(self):
        self.service.handle_request.side_effect = ValueError

        with self.assertLogs('wazo_confgend.server', 'ERROR'):
            assert_that(self.request(), equal_to(b''))

        self.service.handle_request.side_effect = None
        assert_that(self.request(), equal_to(b'some content'))

    def test_that_an_idle_connection_is_closed(self):
        self.server.request_timeout = 0.05

        with self.connect() as connection:
            assert_that(self.read(connection), equal_to(b''))

        self.service.handle_request.assert_not_called()

    def test_that_a_reset_connection_is_not_an_error(self):
        with self.assertNoLogs('wazo_confgend.server', 'ERROR'):
            with self.connect() as connection:
                reset_on_close = struct.pack('ii', 1, 0)
                connection.setsockopt(
                    socket.SOL_SOCKET, socket.SO_LINGER, reset_on_close
                )
            assert_that(self.request(), equal_to(b'some content'))

    def test_that_requests_are_handled_one_at_a_time(self):
        running = []
        simultaneous = []

        def handle_request(data):
            running.append(data)
            simultaneous.append(len(running))
            time.sleep(0.01)
            running.remove(data)
            return b'some content'

        self.service.handle_request.side_effect = handle_request
        count = 5

        with ThreadPoolExecutor(max_workers=count) as executor:
            list(executor.map(lambda _: self.request(), range(count)))

        assert_that(simultaneous, equal_to([1] * count))
