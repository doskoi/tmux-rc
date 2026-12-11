import json
import os
import subprocess
import sys

import pytest


@pytest.mark.parametrize(
    ("overrides", "expected"),
    [
        (None, [1.5, 0.1, 0.25]),
        (("2.75", "0.2", "0.4"), [2.75, 0.2, 0.4]),
        (("invalid", "invalid", "invalid"), [1.5, 0.1, 0.25]),
        (("nan", "inf", "-inf"), [1.5, 0.1, 0.25]),
        (("0", "0", "0"), [0.25, 0.05, 0.1]),
        (("-1", "-1", "-1"), [0.25, 0.05, 0.1]),
        (("0.01", "0.01", "0.01"), [0.25, 0.05, 0.1]),
    ],
)
def test_poll_intervals_at_daemon_import(overrides, expected):
    keys = ("TMUXRC_POLL_SECONDS", "TMUXRC_FAST_POLL_SECONDS", "TMUXRC_LIVE_CHECK_SECONDS")
    env = {key: value for key, value in os.environ.items() if key not in keys}
    env["PYTHON_DOTENV_DISABLED"] = "1"
    if overrides is not None:
        env.update(zip(keys, overrides, strict=True))

    result = subprocess.run(
        [
            sys.executable,
            "-c",
            (
                "import json\n"
                "from openbus import server, watcher\n"
                "from openbus.llm import _DEADLINE_S\n"
                "print(json.dumps([watcher.POLL_SECONDS, watcher.FAST_POLL,\n"
                "                  server.LIVE_CHECK_SECONDS, watcher.STALE_AFTER_SECONDS, "
                "_DEADLINE_S]))\n"
            ),
        ],
        check=True,
        capture_output=True,
        text=True,
        env=env,
        timeout=60,
    )
    *intervals, stale_after, deadline = json.loads(result.stdout)
    assert intervals == expected
    assert stale_after == 2 * deadline + 5 * expected[0]
