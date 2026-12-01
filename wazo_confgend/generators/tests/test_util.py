# Copyright 2015-2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later

import io
import unittest

from hamcrest import assert_that, equal_to

from wazo_confgend.generators.util import (
    AsteriskFileWriter,
    format_ast_comment,
    format_ast_object_option,
    format_ast_option,
    format_ast_section,
    format_ast_section_tpl,
    format_ast_section_using_tpl,
    strip_control_characters,
)


class TestAsteriskFileWriter(unittest.TestCase):
    def setUp(self):
        self.output = io.StringIO()
        self.ast_file = AsteriskFileWriter(self.output)

    def test_write_section(self):
        self.ast_file.write_section('foobar')

        assert_that(self.output.getvalue(), equal_to('[foobar]\n'))

    def test_write_section_tpl(self):
        self.ast_file.write_section_tpl('foobar')

        assert_that(self.output.getvalue(), equal_to('[foobar](!)\n'))

    def test_write_section_using_tpl(self):
        self.ast_file.write_section_using_tpl('foobar', 'base')

        assert_that(self.output.getvalue(), equal_to('[foobar](base)\n'))

    def test_write_option(self):
        self.ast_file.write_option('foo', 'bar')

        assert_that(self.output.getvalue(), equal_to('foo = bar\n'))

    def test_write_options(self):
        self.ast_file.write_options([('foo', 'bar'), ('pow', 'bang')])

        assert_that(self.output.getvalue(), equal_to('foo = bar\npow = bang\n'))

    def test_write_object_option(self):
        self.ast_file.write_object_option('foo', 'bar')

        assert_that(self.output.getvalue(), equal_to('foo => bar\n'))


class TestStripControlCharacters(unittest.TestCase):
    def test_control_characters_are_removed(self):
        for char in ['\n', '\r', '\t', '\x00', '\x1b', '\x7f', '\x85', '\x9f']:
            assert_that(strip_control_characters(f'a{char}b{char}'), equal_to('ab'))

    def test_other_values_are_unchanged(self):
        for value in ['', 'Support Queue', 'Service après-vente', '客服', 42, None]:
            assert_that(strip_control_characters(value), equal_to(value))


class TestFormatOnOneLine(unittest.TestCase):
    def test_comment(self):
        assert_that(
            format_ast_comment('Sales\nextra = line'), equal_to('; Salesextra = line')
        )

    def test_option(self):
        assert_that(format_ast_option('label', 'a\r\nb'), equal_to('label = ab'))
        assert_that(format_ast_option('a\nb', 'v'), equal_to('ab = v'))

    def test_section(self):
        assert_that(format_ast_section('s\nx'), equal_to('[sx]'))

    def test_section_tpl(self):
        assert_that(format_ast_section_tpl('s\nx'), equal_to('[sx](!)'))

    def test_section_using_tpl(self):
        assert_that(format_ast_section_using_tpl('s\nx', 't\ny'), equal_to('[sx](ty)'))

    def test_object_option(self):
        assert_that(format_ast_object_option('a\nb', 'c\td'), equal_to('ab => cd'))

    def test_writer_writes_one_line(self):
        output = io.StringIO()
        writer = AsteriskFileWriter(output)
        writer.write_section('s', comment='Sales\nextra = line')
        writer.write_option('label', 'a\nextra = line')

        assert_that(
            output.getvalue(),
            equal_to('; Salesextra = line\n[s]\nlabel = aextra = line\n'),
        )
