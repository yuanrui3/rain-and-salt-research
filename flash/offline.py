"""Run only local fixture checks, suppressing variable timing and diagnostic logs."""
import contextlib
import io
import unittest
import test_camera
import test_catalog

if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    for module,count in ((test_catalog,3),(test_camera,6)):
        suite=unittest.defaultTestLoader.loadTestsFromModule(module)
        with contextlib.redirect_stdout(io.StringIO()):
            result=unittest.TextTestRunner(stream=io.StringIO()).run(suite)
        if not result.wasSuccessful() or result.testsRun!=count or result.skipped:
            raise RuntimeError((module.__name__,result.errors,result.failures,result.skipped))
        print(module.__name__,count,'offline checks passed')
