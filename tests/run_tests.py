#!/usr/bin/env python3
"""Test runner tanpa dependensi (alternatif pytest).

Menjalankan semua fungsi test_* dari modul test di folder ini.
"""
import importlib
import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)

TEST_MODULES = ["test_srt", "test_schemas", "test_config"]


def main() -> int:
    passed = 0
    failed = 0
    for modname in TEST_MODULES:
        mod = importlib.import_module(modname)
        funcs = [v for k, v in sorted(vars(mod).items()) if k.startswith("test_") and callable(v)]
        for fn in funcs:
            try:
                fn()
                print(f"  PASS  {modname}.{fn.__name__}")
                passed += 1
            except Exception:  # noqa: BLE001
                print(f"  FAIL  {modname}.{fn.__name__}")
                traceback.print_exc()
                failed += 1
    total = passed + failed
    print(f"\n{passed}/{total} tes lulus" + (" ✅" if failed == 0 else " ❌"))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
