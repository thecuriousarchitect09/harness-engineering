import builtins, runpy
import harness  # reads the level from the command line

builtins.input = lambda *_: "y"  # auto-approve: throwaway copy only
passed = 0
for i in range(10):
    runpy.run_path("reset.py")
    harness.run(harness.TASK)
    passed += harness.run_tests()[0]
print(f"Level {harness.LEVEL}: {passed}/10 passed")