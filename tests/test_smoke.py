import byoo


def test_package_exposes_version():
    assert isinstance(byoo.__version__, str)
    assert byoo.__version__
