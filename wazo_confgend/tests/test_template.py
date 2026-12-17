# Copyright 2016-2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later


from os.path import basename
from unittest import TestCase

from hamcrest import (
    assert_that,
    contains_string,
    equal_to,
    has_item,
    is_not,
    starts_with,
)
from jinja2 import PackageLoader

from ..template import TemplateHelper


class TestTemplateHelper(TestCase):
    def setUp(self):
        self.loader = PackageLoader('wazo_confgend', 'tests/templates')
        self.tpl_helper = TemplateHelper(self.loader)

    def test_get_template(self):
        template = self.tpl_helper.get_template('foo')

        assert_that(
            basename(template._jinja_template.filename or ''), equal_to('foo.jinja')
        )

    def test_get_customizable_template(self):
        template = self.tpl_helper.get_customizable_template('foo', 'custom')

        assert_that(
            basename(template._jinja_template.filename or ''),
            equal_to('foo-custom.jinja'),
        )

    def test_get_customizable_template_no_custom(self):
        template = self.tpl_helper.get_customizable_template('foo', 'mrgbl')

        assert_that(
            basename(template._jinja_template.filename or ''), equal_to('foo.jinja')
        )

    def test_dump_template(self):
        template = self.tpl_helper.get_template('foo')

        output = template.dump({'value': 'hello world'})

        assert_that(output, contains_string('hello world'))


class TestIVRTemplate(TestCase):
    def setUp(self):
        loader = PackageLoader('wazo_confgend', 'templates')
        self.template = TemplateHelper(loader).get_template('asterisk/extensions/ivr')

    def test_ivr_escaping_choices_destinations(self):
        ivr = {
            'id': 42,
            'choices': [
                {
                    'destination': {'gosub_args': 'queue,1,5.0;2;'},
                    'exten': '1',
                }
            ],
        }

        output = self.template.dump({'ivr': ivr})

        assert_that(
            output,
            contains_string(r'Gosub(forward,s,1(queue,1,5.0\;2\;'),
        )

    def test_ivr_escaping_timeout_destination(self):
        ivr = {
            'id': 42,
            'timeout_destination': {'gosub_args': 'queue,1,5.0;2;'},
        }

        output = self.template.dump({'ivr': ivr})

        assert_that(
            output,
            contains_string(r'Gosub(forward,s,1(queue,1,5.0\;2\;'),
        )

    def test_ivr_escaping_invalid_destination(self):
        ivr = {
            'id': 42,
            'invalid_destination': {'gosub_args': 'queue,1,5.0;2;'},
        }

        output = self.template.dump({'ivr': ivr})

        assert_that(
            output,
            contains_string(r'Gosub(forward,s,1(queue,1,5.0\;2\;'),
        )

    def test_ivr_escaping_abort_destination(self):
        ivr = {
            'id': 42,
            'abort_destination': {'gosub_args': 'queue,1,5.0;2;'},
        }

        output = self.template.dump({'ivr': ivr})

        assert_that(
            output,
            contains_string(r'Gosub(forward,s,1(queue,1,5.0\;2\;'),
        )

    def test_ivr_sounds_on_one_line(self):
        sounds = ['greeting_sound', 'menu_sound', 'invalid_sound', 'abort_sound']
        for sound in sounds:
            ivr = {'id': 42, 'timeout': 5, sound: 'm\nextra = line'}

            lines = self.template.dump({'ivr': ivr}).split('\n')

            assert_that(lines, is_not(has_item(starts_with('extra'))), sound)
            assert_that(lines, has_item(contains_string('(mextra = line)')), sound)

    def test_ivr_destinations_and_exten_on_one_line(self):
        destination = {'gosub_args': 'x\nextra = line'}
        ivr = {
            'id': 42,
            'choices': [{'destination': destination, 'exten': '1\nextra = line'}],
            'timeout_destination': destination,
            'invalid_destination': destination,
            'abort_destination': destination,
        }

        lines = self.template.dump({'ivr': ivr}).split('\n')

        assert_that(lines, is_not(has_item(starts_with('extra'))))
        assert_that(
            lines,
            has_item('same  =   n,Gosub(forward,s,1(xextra = line))'),
        )
        assert_that(
            lines,
            has_item('exten = 1extra = line,n,Gosub(forward,s,1(xextra = line))'),
        )

    def test_ivr_integers_render_as_before(self):
        ivr = {'id': 42, 'timeout': 5, 'menu_sound': 'menu'}

        lines = self.template.dump({'ivr': ivr}).split('\n')

        assert_that(lines, has_item('[xivo-ivr-42]'))
        assert_that(lines, has_item('same  =   n,WaitExten(5)'))
        assert_that(lines, has_item('same  =   n,Background(menu)'))


class TestMOHTemplate(TestCase):
    def setUp(self):
        loader = PackageLoader('wazo_confgend', 'templates')
        self.template = TemplateHelper(loader).get_template('asterisk/musiconhold')

    def test_application_on_one_line(self):
        moh = {
            'name': 'm',
            'mode': 'custom',
            'application': '/usr/bin/x\nextra = line',
            'sort': None,
        }
        context = {'moh_list': [moh], 'base_directory': '/d', 'sort_map': {}}

        lines = self.template.dump(context).split('\n')

        assert_that(lines, is_not(has_item(starts_with('extra'))))
        assert_that(lines, has_item('application = /usr/bin/xextra = line'))


class TestTemplateWithoutFilter(TestCase):
    def test_macro_lines_are_kept(self):
        loader = PackageLoader('wazo_confgend', 'tests/templates')
        template = TemplateHelper(loader).get_template('macro')

        output = template.dump({'value': 'a\nb'})

        assert_that(output, equal_to('\nline one\nline two\na\nb'))
