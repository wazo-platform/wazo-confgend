#!/usr/bin/env python
# Copyright 2016-2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later

from setuptools import find_packages, setup

setup(
    name='wazo-confgend',
    version='0.2',
    description='Wazo configurations generator',
    author='Wazo Authors',
    author_email='dev@wazo.community',
    url='http://wazo-platform.org',
    license='GPLv3',
    include_package_data=True,
    packages=find_packages(),
    entry_points={
        'console_scripts': [
            'wazo-confgend=wazo_confgend.main:main',
            'wazo-confgend-wait=wazo_confgend.wait:main',
        ],
        'wazo_confgend.asterisk.confbridge.conf': [
            'wazo = wazo_confgend.plugins.confbridge_conf:ConfBridgeConfGenerator',
        ],
        'wazo_confgend.asterisk.hep.conf': [
            'wazo = wazo_confgend.plugins.hep_conf:HEPConfGenerator',
        ],
        'wazo_confgend.asterisk.modules.conf': [
            'wazo = wazo_confgend.plugins.modules_conf:ModulesConfGenerator',
        ],
        'wazo_confgend.asterisk.musiconhold.conf': [
            'wazo = wazo_confgend.plugins.musiconhold_conf:MOHConfGenerator',
        ],
        'wazo_confgend.asterisk.rtp.conf': [
            'wazo = wazo_confgend.plugins.rtp_conf:RTPConfGenerator',
        ],
        'wazo_confgend.asterisk.pjsip.conf': [
            'wazo = wazo_confgend.plugins.pjsip_conf:PJSIPConfGenerator',
        ],
        'wazo_confgend.provd.network.yml': [
            'wazo = wazo_confgend.plugins.provd_conf:ProvdNetworkConfGenerator',
        ],
        'wazo_confgend.asterisk.features.conf': [
            'wazo = wazo_confgend.plugins.features_conf:FeaturesConfGenerator',
        ],
        'wazo_confgend.wazo.uuid.yml': [
            'wazo = wazo_confgend.plugins.wazo_conf:WazoUUIDConfGenerator',
        ],
        'wazo_confgend.phoned.config.yml': [
            'wazo = wazo_confgend.plugins.phoned_conf:PhonedConfGenerator',
        ],
        'wazo_confgend.asterisk.queueskills.conf': [
            'wazo = wazo_confgend.plugins.queueskills_conf:QueueSkillsConfGenerator',
        ],
        'wazo_confgend.asterisk.queueskillrules.conf': [
            'wazo = wazo_confgend.plugins.queueskillrules_conf:QueueSkillRulesConfGenerator',
        ],
        'wazo_confgend.asterisk.queues.conf': [
            'wazo = wazo_confgend.plugins.queues_conf:QueuesConfGenerator',
        ],
        'wazo_confgend.asterisk.res_parking.conf': [
            'wazo = wazo_confgend.plugins.res_parking_conf:ResParkingConfGenerator',
        ],
        'wazo_confgend.asterisk.iax.conf': [
            'wazo = wazo_confgend.plugins.iax_conf:IaxConfGenerator',
        ],
        'wazo_confgend.asterisk.voicemail.conf': [
            'wazo = wazo_confgend.plugins.voicemail_conf:VoicemailConfGenerator',
        ],
        'wazo_confgend.asterisk.sccp.conf': [
            'wazo = wazo_confgend.plugins.sccp_conf:SccpConfGenerator',
        ],
        'wazo_confgend.asterisk.extensions.conf': [
            'wazo = wazo_confgend.plugins.extensions_conf:ExtensionsConfGenerator',
        ],
    },
)
