# Copyright 2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import socket
import threading
import unittest
from unittest.mock import patch

from hamcrest import assert_that, calling, equal_to, raises

from ..wait import main, wait_for_port

HOST = '127.0.0.1'


class TestWaitForPort(unittest.TestCase):
    def setUp(self):
        self.socket = socket.socket()
        self.addCleanup(self.socket.close)
        self.socket.bind((HOST, 0))
        self.port = self.socket.getsockname()[1]

    def test_port_open(self):
        self.socket.listen()

        assert_that(wait_for_port(HOST, self.port, 5, 0.01), equal_to(True))

    def test_port_opened_later(self):
        timer = threading.Timer(0.05, self.socket.listen)
        timer.start()
        self.addCleanup(timer.join)

        assert_that(wait_for_port(HOST, self.port, 5, 0.01), equal_to(True))

    def test_port_never_open(self):
        assert_that(wait_for_port(HOST, self.port, 0.05, 0.01), equal_to(False))


@patch('wazo_confgend.wait.load_config')
@patch('wazo_confgend.wait.wait_for_port')
class TestMain(unittest.TestCase):
    def test_listen_on_all_addresses(self, wait, load_config):
        load_config.return_value = {'listen_address': '', 'listen_port': 8669}

        main()

        assert_that(wait.call_args.args[:2], equal_to((HOST, 8669)))

    def test_listen_on_one_address(self, wait, load_config):
        load_config.return_value = {'listen_address': '192.0.2.1', 'listen_port': 8669}

        main()

        assert_that(wait.call_args.args[:2], equal_to(('192.0.2.1', 8669)))

    def test_exit_status_on_timeout(self, wait, load_config):
        load_config.return_value = {'listen_address': '', 'listen_port': 8669}
        wait.return_value = False

        assert_that(calling(main), raises(SystemExit, 'Could not connect'))
