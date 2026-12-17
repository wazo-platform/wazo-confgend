# Copyright 2015-2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later


import yaml
from xivo_dao import phone_access_dao


class PhonedConfGenerator:
    def __init__(self, dependencies):
        pass

    def generate(self):
        authorized_subnets = phone_access_dao.get_authorized_subnets()
        content = {'rest_api': {'authorized_subnets': authorized_subnets}}
        return yaml.safe_dump(content)
