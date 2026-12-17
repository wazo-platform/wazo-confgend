# Copyright 2012-2026 The Wazo Authors  (see the AUTHORS file)
# Copyright (C) 2016 Proformatique Inc.
# SPDX-License-Identifier: GPL-3.0-or-later


import textwrap
import unittest
from unittest.mock import Mock, patch

from hamcrest import assert_that, equal_to, has_item, is_not, starts_with
from xivo_dao.alchemy.voicemail import Voicemail

from wazo_confgend.generators.tests.util import (
    assert_config_equal,
    assert_generates_config,
)

from ..voicemail_conf import VoicemailConfGenerator, _VoicemailConf, _VoicemailGenerator


class TestVoicemailGenerator(unittest.TestCase):
    def test_given_no_voicemails_when_generating_then_generates_nothing(self):
        generator = _VoicemailGenerator([])

        output = generator.generate()

        assert_that(output, equal_to(''))

    def test_given_voicemail_with_minimal_parameters_when_generating_then_generates_one_entry(
        self,
    ):
        generator = _VoicemailGenerator(
            [
                Voicemail(
                    name='myvoicemail', number='1000', context='default', options=[]
                ),
            ]
        )

        expected = textwrap.dedent(
            """\
            [default]
            1000 => ,myvoicemail,,,deletevoicemail=no

            """
        )

        output = generator.generate()
        assert_that(output, equal_to(expected))

    def test_given_voicemail_with_all_parameters_when_generating_then_generates_one_entry(
        self,
    ):
        generator = _VoicemailGenerator(
            [
                Voicemail(
                    name='myvoicemail',
                    number='1000',
                    context='default',
                    password='1234',
                    email='email@example.com',
                    pager='pager@example.com',
                    language='fr_FR',
                    timezone='eu-fr',
                    attach_audio=True,
                    delete_messages=True,
                    max_messages=5,
                    ask_password=True,
                    options=[["volgain", "0.5"], ["saycid", "yes"]],
                ),
            ]
        )

        expected = textwrap.dedent(
            """\
            [default]
            1000 => 1234,myvoicemail,email@example.com,pager@example.com,language=fr_FR|tz=eu-fr|attach=yes|deletevoicemail=yes|maxmsg=5|volgain=0.5|saycid=yes

            """
        )

        output = generator.generate()
        assert_that(output, equal_to(expected))

    def test_given_voicemail_parameter_with_special_characters_when_generating_then_escapes_characters(
        self,
    ):
        generator = _VoicemailGenerator(
            [
                Voicemail(
                    name='myvoicemail',
                    number='1000',
                    context='default',
                    options=[
                        ["emailbody", "howdy\thello\nworld\r|!"],
                    ],
                ),
            ]
        )

        expected = textwrap.dedent(
            """\
            [default]
            1000 => ,myvoicemail,,,deletevoicemail=no|emailbody=howdy\\thello\\nworld\\r!

            """
        )

        output = generator.generate()
        assert_that(output, equal_to(expected))

    def test_given_two_voicemails_in_same_context_when_generating_then_generates_two_entries(
        self,
    ):
        generator = _VoicemailGenerator(
            [
                Voicemail(
                    name='myvoicemail', number='1000', context='default', options=[]
                ),
                Voicemail(
                    name='othervoicemail', number='1001', context='default', options=[]
                ),
            ]
        )

        expected = textwrap.dedent(
            """\
            [default]
            1000 => ,myvoicemail,,,deletevoicemail=no
            1001 => ,othervoicemail,,,deletevoicemail=no

            """
        )

        output = generator.generate()
        assert_that(output, equal_to(expected))

    def test_given_two_voicemails_in_different_contexts_when_generating_then_generates_two_contexts(
        self,
    ):
        generator = _VoicemailGenerator(
            [
                Voicemail(
                    name='myvoicemail', number='1000', context='default', options=[]
                ),
                Voicemail(
                    name='othervoicemail', number='1001', context='otherctx', options=[]
                ),
            ]
        )

        expected = textwrap.dedent(
            """\
            [default]
            1000 => ,myvoicemail,,,deletevoicemail=no

            [otherctx]
            1001 => ,othervoicemail,,,deletevoicemail=no

            """
        )

        output = generator.generate()
        assert_that(output, equal_to(expected))

    def test_given_voicemail_with_line_breaks_when_generating_then_one_line(self):
        generator = _VoicemailGenerator(
            [
                Voicemail(
                    name='x\ny',
                    number='1000',
                    context='default',
                    email='x\ny',
                    pager='x\ny',
                    options=[['k\nextra = line', 'v']],
                ),
            ]
        )

        expected = textwrap.dedent(
            """\
            [default]
            1000 => ,xy,xy,xy,deletevoicemail=no|kextra = line=v

            """
        )

        output = generator.generate()
        assert_that(output, equal_to(expected))
        assert_that(output.split('\n'), is_not(has_item(starts_with('extra'))))

    def test_given_context_with_line_break_when_generating_then_one_line(self):
        generator = _VoicemailGenerator(
            [Voicemail(name='n', number='1000', context='c\nextra = line', options=[])]
        )

        output = generator.generate()

        assert_that(output.split('\n')[0], equal_to('[cextra = line]'))


class TestVoicemailConf(unittest.TestCase):
    @patch(
        'xivo_dao.asterisk_conf_dao.find_voicemail_general_settings',
        Mock(return_value=[]),
    )
    def setUp(self):
        self.voicemail_generator = Mock(_VoicemailGenerator)
        self.voicemail_generator.generate.return_value = ''

        self.voicemail_conf = _VoicemailConf(self.voicemail_generator)
        self.voicemail_conf._voicemail_settings = []

    def test_empty_sections(self):
        assert_generates_config(
            self.voicemail_conf,
            '''
            [general]

            [zonemessages]
        ''',
        )

    @patch(
        'xivo_dao.asterisk_conf_dao.find_voicemail_general_settings',
        Mock(return_value=[]),
    )
    def test_non_ascii_voicemail(self):
        voicemail_generator = Mock(_VoicemailGenerator)
        voicemail_generator.generate.return_value = '[defaulté]'
        voicemail_conf = _VoicemailConf(voicemail_generator)
        voicemail_conf._voicemail_settings = []

        assert_generates_config(
            voicemail_conf,
            '''
            [general]

            [zonemessages]

            [defaulté]
        ''',
        )

    def test_one_element_general_section(self):
        self.voicemail_conf._voicemail_settings = [
            {'category': 'general', 'var_name': 'foo', 'var_val': 'bar'}
        ]

        assert_generates_config(
            self.voicemail_conf,
            '''
            [general]
            foo = bar

            [zonemessages]
        ''',
        )

    def test_one_element_zonemessages_section(self):
        self.voicemail_conf._voicemail_settings = [
            {'category': 'zonemessages', 'var_name': 'foo', 'var_val': 'bar'}
        ]

        assert_generates_config(
            self.voicemail_conf,
            '''
            [general]

            [zonemessages]
            foo = bar
        ''',
        )

    def test_escape_general_emailbody_option(self):
        self.voicemail_conf._voicemail_settings = [
            {'category': 'general', 'var_name': 'emailbody', 'var_val': 'foo\nbar'}
        ]

        assert_generates_config(
            self.voicemail_conf,
            '''
            [general]
            emailbody = foo\\nbar

            [zonemessages]
        ''',
        )

    def test_voicemail_generation_included_in_config(self):
        self.voicemail_generator.generate.return_value = textwrap.dedent(
            """\
            [default]
            1000 => ,myvoicemail,,,

            """
        )

        assert_generates_config(
            self.voicemail_conf,
            '''
            [general]

            [zonemessages]

            [default]
            1000 => ,myvoicemail,,,
        ''',
        )


class TestVoicemailConfGenerator(unittest.TestCase):
    @patch('xivo_dao.resources.voicemail.dao.find_all_by')
    @patch('xivo_dao.asterisk_conf_dao.find_voicemail_general_settings')
    def test_generate_again_after_a_change(self, find_general_settings, find_all_by):
        find_general_settings.return_value = []
        find_all_by.return_value = []
        generator = VoicemailConfGenerator({})
        generator.generate()
        find_general_settings.return_value = [
            {'category': 'general', 'var_name': 'foo', 'var_val': 'bar'}
        ]
        find_all_by.return_value = [
            Voicemail(name='n', number='1000', context='default', options=[])
        ]

        assert_config_equal(
            generator.generate(),
            '''
            [general]
            foo = bar

            [zonemessages]

            [default]
            1000 => ,n,,,deletevoicemail=no
        ''',
        )
