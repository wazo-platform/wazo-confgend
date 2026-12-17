# Copyright 2016-2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import pathlib
import socket
import subprocess
from collections.abc import Iterable, Iterator
from concurrent.futures import ThreadPoolExecutor

from wazo_test_helpers import asset_launching_test_case

INTERNAL_CONFGEND_PORT = 8669
DEFAULT_CONFGEND_CLIENT_TIMEOUT = 10
DEFAULT_TIMEOUT = 10


def normalize_lines(line_stream: Iterable[str]) -> Iterator[str]:
    for line in line_stream:
        line = line.strip()
        if line:
            yield line


def run(cmd: list[str], timeout: int = DEFAULT_TIMEOUT) -> subprocess.CompletedProcess:
    result = subprocess.run(
        cmd, capture_output=True, text=True, check=True, timeout=timeout
    )
    return result


def read_conf_file(path):
    with open(path) as file:
        conf = file.readlines()
        return list(normalize_lines(conf))


class BaseTestCase(asset_launching_test_case.AssetLaunchingTestCase):
    service = "confgend"
    assets_root = pathlib.Path(__file__).parent.parent / "assets"
    asset = "base"

    @classmethod
    def confgen(cls, args):
        host = "127.0.0.1"
        port = cls.service_port(INTERNAL_CONFGEND_PORT, 'confgend')
        timeout = DEFAULT_CONFGEND_CLIENT_TIMEOUT
        with cls.capture_logs() as captured:
            completed = run(
                [
                    "wazo-confgen",
                    "--port",
                    str(port),
                    "--host",
                    host,
                    "--timeout",
                    str(timeout),
                    *args,
                ],
                timeout,
            )
        logs = captured.result()
        assert f"serving {args[0]}" in logs
        assert f"No handler found for {args[0]}" not in logs
        assert "unexpected error raised by handler" not in logs
        return completed


class TestConfgenDefaults(BaseTestCase):
    def test_uuid_yml(self):
        completed = self.confgen(["wazo/uuid.yml"])
        assert completed.returncode == 0

    def test_phoned_config_yml(self):
        completed = self.confgen(["phoned/config.yml"])
        assert completed.returncode == 0

    def test_provd_network_yml(self):
        completed = self.confgen(["provd/network.yml"])
        assert completed.returncode == 0

    def test_pjsip_conf(self):
        completed = self.confgen(["asterisk/pjsip.conf"])
        expected_lines = read_conf_file("suite/pjsip_void.conf")
        actual_lines = list(normalize_lines(completed.stdout.splitlines()))
        assert actual_lines == expected_lines

    def test_features_conf(self):
        completed = self.confgen(["asterisk/features.conf"])
        assert completed.returncode == 0

    def test_extensions_conf(self):
        completed = self.confgen(["asterisk/extensions.conf"])
        assert completed.returncode == 0

    def test_queueskills_conf(self):
        completed = self.confgen(["asterisk/queueskills.conf"])
        assert completed.returncode == 0

    def test_queueskillrules_conf(self):
        completed = self.confgen(["asterisk/queueskillrules.conf"])
        assert completed.returncode == 0

    def test_iax_conf(self):
        completed = self.confgen(["asterisk/iax.conf"])
        assert completed.returncode == 0

    def test_queues_conf(self):
        completed = self.confgen(["asterisk/queues.conf"])
        assert completed.returncode == 0

    def test_confbridge_conf(self):
        completed = self.confgen(["asterisk/confbridge.conf"])
        assert completed.returncode == 0

    def test_modules_conf(self):
        completed = self.confgen(["asterisk/modules.conf"])
        assert completed.returncode == 0

    def test_musiconhold_conf(self):
        completed = self.confgen(["asterisk/musiconhold.conf"])
        assert completed.returncode == 0

    def test_hep_conf(self):
        completed = self.confgen(["asterisk/hep.conf"])
        assert completed.returncode == 0

    def test_rtp_conf(self):
        completed = self.confgen(["asterisk/rtp.conf"])
        assert completed.returncode == 0

    def test_voicemail_conf(self):
        completed = self.confgen(["asterisk/voicemail.conf"])
        assert completed.returncode == 0

    def test_res_parking_conf(self):
        completed = self.confgen(["asterisk/res_parking.conf"])
        assert completed.returncode == 0

    def test_sccp_conf(self):
        completed = self.confgen(["asterisk/sccp.conf"])
        assert completed.returncode == 0


class TestSocket(BaseTestCase):
    filename = 'asterisk/res_parking.conf'
    cache_path = f'/var/cache/wazo-confgend/{filename}'

    @classmethod
    def connect(cls):
        port = cls.service_port(INTERNAL_CONFGEND_PORT, 'confgend')
        return socket.create_connection(('127.0.0.1', port), timeout=DEFAULT_TIMEOUT)

    @classmethod
    def request(cls, command):
        with cls.connect() as connection:
            connection.sendall(command.encode('utf-8'))
            with connection.makefile('rb') as response:
                return response.read().decode('utf-8')

    def write_cache(self, content):
        self.docker_exec(
            ['sh', '-c', f"printf '{content}' > {self.cache_path}"],
            service_name='confgend',
        )

    def test_request_without_newline(self):
        assert '[default]' in self.request(self.filename)

    def test_request_with_newline(self):
        assert '[default]' in self.request(f'{self.filename}\n')

    def test_unknown_file(self):
        assert self.request('asterisk/unknown.conf') == ''

    def test_malformed_request(self):
        assert self.request('malformed') == ''

    def test_connection_without_request(self):
        with self.capture_logs() as captured:
            with self.connect():
                pass
            response = self.request(self.filename)

        assert '[default]' in response
        assert 'Traceback' not in captured.result()

    def test_idle_connection_does_not_block_the_others(self):
        with self.connect():
            assert '[default]' in self.request(self.filename)

    def test_simultaneous_requests(self):
        expected = self.request(self.filename)
        count = 30

        with ThreadPoolExecutor(max_workers=count) as executor:
            responses = list(executor.map(self.request, [self.filename] * count))

        assert responses == [expected] * count

    def test_cached(self):
        generated = self.request(self.filename)
        self.write_cache('from cache')

        assert self.request(f'{self.filename} cached') == 'from cache'
        assert self.request(self.filename) == generated
        assert self.request(f'{self.filename} cached') == generated

    def test_invalidate(self):
        generated = self.request(self.filename)
        self.write_cache('from cache')

        assert self.request(f'{self.filename} invalidate') == ''
        assert self.request(f'{self.filename} cached') == generated
