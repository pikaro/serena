import logging

from solidlsp.ls_config import Language
from solidlsp.ls_process import LanguageServerProcess
from solidlsp.lsp_protocol_handler.server import ProcessLaunchInfo


def _make_ls_process() -> LanguageServerProcess:
    return LanguageServerProcess(
        process_launch_info=ProcessLaunchInfo(cmd="dummy", cwd="."),
        language=Language.PYTHON,
        determine_log_level=lambda _line: logging.ERROR,
    )


def test_format_stderr_message_without_active_file() -> None:
    ls_process = _make_ls_process()

    assert ls_process._format_stderr_message("plain stderr line\n") == "plain stderr line"


def test_format_stderr_message_with_active_file() -> None:
    ls_process = _make_ls_process()

    with ls_process.active_file_context("src/main.cpp"):
        assert ls_process._format_stderr_message("stderr line\n") == "[active_file=src/main.cpp] stderr line"


def test_active_file_context_is_stack_based() -> None:
    ls_process = _make_ls_process()

    with ls_process.active_file_context("src/main.cpp"):
        with ls_process.active_file_context("include/foo.hpp"):
            assert ls_process._format_stderr_message("stderr line\n") == "[active_file=include/foo.hpp] stderr line"

        assert ls_process._format_stderr_message("stderr line\n") == "[active_file=src/main.cpp] stderr line"
