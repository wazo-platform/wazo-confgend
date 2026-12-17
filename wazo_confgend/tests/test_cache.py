# Copyright 2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later

import tempfile
import unittest

from hamcrest import assert_that, calling, equal_to, raises

from ..cache import FileCache

KEY = 'asterisk/pjsip.conf'
CONTENT_FAILING_ON_WRITE = '\ud800'


class TestFileCache(unittest.TestCase):
    def setUp(self):
        cache_dir = tempfile.TemporaryDirectory()
        self.addCleanup(cache_dir.cleanup)
        self.cache = FileCache(cache_dir.name)

    def test_that_an_empty_content_is_cached(self):
        self.cache.put(KEY, '')

        assert_that(self.cache.get(KEY), equal_to(''))

    def test_that_a_failed_write_keeps_the_previous_content(self):
        self.cache.put(KEY, 'previous content')

        assert_that(
            calling(self.cache.put).with_args(KEY, CONTENT_FAILING_ON_WRITE),
            raises(UnicodeEncodeError),
        )

        assert_that(self.cache.get(KEY), equal_to('previous content'))

    def test_that_a_failed_write_without_previous_content_caches_nothing(self):
        assert_that(
            calling(self.cache.put).with_args(KEY, CONTENT_FAILING_ON_WRITE),
            raises(UnicodeEncodeError),
        )

        assert_that(self.cache.get(KEY), equal_to(None))
