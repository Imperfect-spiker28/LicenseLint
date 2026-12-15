import importlib


def test_init_has_version() -> None:
    if 'licenselint':
        mod = importlib.import_module('licenselint')
        assert hasattr(mod, '__version__')
