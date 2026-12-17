# Copyright 2015-2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from io import StringIO

from xivo_dao.resources.parking_lot import dao as parking_lot_dao

from wazo_confgend.generators.util import AsteriskFileWriter
from wazo_confgend.types import Dependencies


class ResParkingConfGenerator:
    def __init__(self, dependencies: Dependencies) -> None:
        pass

    def generate(self) -> str:
        output = StringIO()
        ast_file = AsteriskFileWriter(output)
        self._generate_default_parking_lot(ast_file)
        self._generate_parking_lots(ast_file)
        return output.getvalue()

    def _generate_default_parking_lot(self, ast_file: AsteriskFileWriter) -> None:
        section = 'default'
        options = [
            ('context', 'wazo-disabled'),
        ]

        ast_file.write_section(section)
        ast_file.write_options(options)

    def _generate_parking_lots(self, ast_file: AsteriskFileWriter) -> None:
        for parking_lot in parking_lot_dao.find_all_by():
            if not parking_lot.extensions:
                continue

            section = f'parkinglot-{parking_lot.id}'
            options = [
                ('parkext', parking_lot.extensions[0].exten),
                ('context', parking_lot.extensions[0].context),
                ('parkedmusicclass', parking_lot.music_on_hold or ''),
                (
                    'parkpos',
                    f'{parking_lot.slots_start}-{parking_lot.slots_end}',
                ),
                ('parkingtime', parking_lot.timeout or 0),
                ('findslot', 'next'),
                ('parkext_exclusive', 'yes'),
                ('parkinghints', 'yes'),
                ('comebacktoorigin', 'yes'),
                ('parkedplay', 'caller'),
                ('parkedcalltransfers', 'no'),
                ('parkedcallreparking', 'no'),
                ('parkedcallhangup', 'no'),
                ('parkedcallrecording', 'no'),
            ]

            ast_file.write_section(section)
            ast_file.write_options(options)
