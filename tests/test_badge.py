import os

from tests.helper import activate_requests_mock, get_path, project, read_file_content


def assert_patch_file(basename: str) -> None:
    rendered = project.patch_file(
        src=f"badge/{basename}_template.rst",
        dest=f"badge/{basename}_tmp.rst",
    )
    expected = read_file_content(f"project/badge/{basename}.rst")
    os.remove(get_path(f"project/badge/{basename}_tmp.rst"))
    assert rendered == expected


@activate_requests_mock
def test_pypi() -> None:
    assert_patch_file("pypi")


@activate_requests_mock
def test_github_workflow() -> None:
    assert_patch_file("github_workflow")


@activate_requests_mock
def test_readthedocs() -> None:
    assert_patch_file("readthedocs")
