# Copyright 2018-2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import random
import tempfile
import unittest
from typing import Any
from unittest.mock import Mock, call, patch

from hamcrest import assert_that, calling, contains_exactly, equal_to, raises

from ..service import ConfgendService


def sample_unicode_string(length):
    # Update this to include code point ranges to be sampled
    include_ranges = [
        (0x0021, 0x0021),
        (0x0023, 0x0026),
        (0x0028, 0x007E),
        (0x00A1, 0x00AC),
        (0x00AE, 0x00FF),
        (0x0100, 0x017F),
        (0x0180, 0x024F),
        (0x2C60, 0x2C7F),
        (0x16A0, 0x16F0),
        (0x0370, 0x0377),
        (0x037A, 0x037E),
        (0x0384, 0x038A),
        (0x038C, 0x038C),
        (0x0000, 0xFFFF),
    ]

    def select_range():
        start, end = random.choice(include_ranges)
        return range(start, end + 1)

    return ''.join(chr(random.choice(select_range())) for i in range(length))


class TestHandleRequest(unittest.TestCase):
    def setUp(self):
        config: Any = {'plugins': {}}
        self.service = ConfgendService(tempfile.gettempdir(), config)
        self.generate = Mock(return_value='some content')
        self.service.generate = self.generate  # type: ignore[method-assign]

    def test_request(self):
        result = self.service.handle_request(b'resource/filename.conf\n')

        assert_that(result, equal_to(b'some content'))
        self.generate.assert_called_once_with('resource', 'filename.conf')

    def test_request_no_result(self):
        self.generate.return_value = None

        result = self.service.handle_request(b'resource/filename.conf\n')

        assert_that(result, equal_to(b''))

    def test_request_with_arguments(self):
        self.service.handle_request(b'resource/filename.conf  arg1    arg2\n')

        self.generate.assert_called_once_with(
            'resource', 'filename.conf', 'arg1', 'arg2'
        )

    def test_request_without_resource(self):
        result = self.service.handle_request(b'filename.conf\n')

        assert_that(result, equal_to(b''))
        self.generate.assert_not_called()

    def test_request_unicode(self):
        # randomly generated unicode string using sample_unicode_string
        filename = r'·ʹ©᛫¨Łã&ͻ!ͻͺ΄ÛͼⱧŎΌÁΌΌëŏᚵᛟⱦⱲ;×ᛘ&ǲ#ǒŽȸ¾ÝȗșΌýΌ#΄%ͽœͲgΌⱴͻÀOⱨΌ{ʹ±GǀᛊΌ!0͵ƕⱹͺⱤºⱪͷΌⱰᚩ#Ƶ#ÙᛊªÖʹ·ͼÑXƍ§Ɔ+ⱴ!§¤Vͷ£'
        self.generate.return_value = filename

        result = self.service.handle_request(
            f'resource/{filename}.conf arg1 arg2\n'.encode()
        )

        assert_that(result, equal_to(filename.encode('utf-8')))
        self.generate.assert_called_once_with(
            'resource', f'{filename}.conf', 'arg1', 'arg2'
        )

    def test_request_bad_encoding(self):
        # test behavior when receiving non-utf-8 garbage
        # generated using os.urandom(20)
        cmd = b'\xferD\x86jJ)\xbf?\xdc\xfe\xa3\xf6l\xbd\x8cs\x0b\xdb\xa4'
        assert_that(
            calling(self.service.handle_request).with_args(cmd),
            raises(UnicodeDecodeError),
        )


class TestGenerate(unittest.TestCase):
    def setUp(self):
        config: Any = {
            'plugins': {},
        }
        cachedir = tempfile.gettempdir()

        self.service = ConfgendService(cachedir, config)
        self.service._handler_factory = self.handler_factory = Mock()
        self.handler = self.handler_factory.get.return_value
        self.get_cached_content = Mock()
        self.service._get_cached_content = (  # type: ignore[method-assign]
            self.get_cached_content
        )
        self.cache = self.service._cache = Mock()

        session_scope_patcher = patch('wazo_confgend.service.session_scope')
        session_scope = session_scope_patcher.start()
        self.addCleanup(session_scope_patcher.stop)
        self.session = session_scope.return_value.__enter__.return_value

    def test_that_the_file_is_generated_from_one_snapshot(self):
        calls = Mock()
        calls.attach_mock(self.session.connection, 'connection')
        calls.attach_mock(self.handler, 'handler')

        self.service.generate('test', 'myfile.yml')

        assert_that(
            calls.mock_calls,
            contains_exactly(
                call.connection(
                    execution_options={'isolation_level': 'REPEATABLE READ'}
                ),
                call.handler(),
            ),
        )

    def test_generate_from_handler(self):
        self.handler.return_value = 'some content'

        result = self.service.generate('test', 'myfile.yml')

        assert_that(result, equal_to(self.handler.return_value))

    def test_that_error_on_generate_returns_cached_value(self):
        self.handler.side_effect = Exception
        self.get_cached_content.return_value = 'cached content'

        result = self.service.generate('test', 'myfile.yml')

        assert_that(result, equal_to(self.get_cached_content.return_value))

    def test_that_error_on_plugin_load_returns_cached_value(self):
        self.handler_factory.get.side_effect = ImportError
        self.get_cached_content.return_value = 'cached content'

        result = self.service.generate('test', 'myfile.yml')

        assert_that(result, equal_to('cached content'))

    def test_that_an_empty_content_replaces_the_cached_value(self):
        self.handler.return_value = ''
        self.get_cached_content.return_value = 'cached content'

        result = self.service.generate('test', 'myfile.yml')

        assert_that(result, equal_to(''))
        self.cache.put.assert_called_once_with('test/myfile.yml', '')

    def test_that_no_content_on_generate_returns_cached_value(self):
        self.handler.return_value = None
        self.get_cached_content.return_value = 'cached content'

        result = self.service.generate('test', 'myfile.yml')

        assert_that(result, equal_to('cached content'))
        self.cache.put.assert_not_called()

    def test_that_the_cached_argument_returns_an_empty_cached_value(self):
        self.get_cached_content.return_value = ''

        result = self.service.generate('test', 'myfile.yml', 'cached')

        assert_that(result, equal_to(''))
        self.handler.assert_not_called()

    def test_that_the_cached_argument_returns_the_cached_value(self):
        self.handler.return_value = 'some content'
        self.get_cached_content.return_value = 'cached content'

        result = self.service.generate('test', 'myfile.yml', 'cached')

        assert_that(result, equal_to(self.get_cached_content.return_value))

    def test_that_the_cached_argument_returns_the_a_generated_value_when_no_cache(self):
        self.handler.return_value = 'some content'
        self.get_cached_content.return_value = None

        result = self.service.generate('test', 'myfile.yml', 'cached')

        assert_that(result, equal_to(self.handler.return_value))

    def test_that_the_cached_argument_caches_an_empty_generated_value(self):
        self.handler.return_value = ''
        self.get_cached_content.return_value = None

        result = self.service.generate('test', 'myfile.yml', 'cached')

        assert_that(result, equal_to(''))
        self.cache.put.assert_called_once_with('test/myfile.yml', '')

    def test_the_invalidate_command(self):
        result = self.service.generate('test', 'myfile.yml', 'invalidate')

        assert_that(result, equal_to(None))
        self.cache.invalidate.assert_called_once_with('test/myfile.yml')
