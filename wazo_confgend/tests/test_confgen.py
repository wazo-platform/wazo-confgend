# Copyright 2018-2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import unittest
from unittest.mock import Mock

from hamcrest import assert_that, calling, raises

from ..confgen import Confgen


class TestConfgen(unittest.TestCase):
    def setUp(self):
        self.handle_request = Mock()
        self.transport = Mock()
        self.protocol = Confgen()
        self.protocol.factory = Mock()
        self.protocol.factory.service.handle_request = self.handle_request
        self.protocol.transport = self.transport

    def test_that_the_response_is_sent(self):
        self.handle_request.return_value = b'some content'

        self.protocol.dataReceived(b'resource/filename.conf')

        self.handle_request.assert_called_once_with(b'resource/filename.conf')
        self.transport.write.assert_called_once_with(b'some content')
        self.transport.loseConnection.assert_called_once_with()

    def test_that_an_empty_response_only_closes_the_connection(self):
        self.handle_request.return_value = b''

        self.protocol.dataReceived(b'resource/filename.conf')

        self.transport.write.assert_not_called()
        self.transport.loseConnection.assert_called_once_with()

    def test_that_an_error_closes_the_connection(self):
        self.handle_request.side_effect = ValueError

        assert_that(
            calling(self.protocol.dataReceived).with_args(b'resource/filename.conf'),
            raises(ValueError),
        )

        self.transport.loseConnection.assert_called_once_with()
