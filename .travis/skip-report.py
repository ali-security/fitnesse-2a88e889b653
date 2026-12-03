"""Print a JUnit totals line and every skipped test grouped by class + reason.

Run last in the Travis script so the summary and the skip report end the log.
"""
import collections
import glob
import os
import sys
import xml.etree.ElementTree as ET

results_dir = sys.argv[1] if len(sys.argv) > 1 else "build/test-results/test"
totals = collections.Counter()
skipped = collections.defaultdict(list)

for path in sorted(glob.glob(os.path.join(results_dir, "*.xml"))):
    root = ET.parse(path).getroot()
    for case in root.iter("testcase"):
        totals["tests"] += 1
        if case.find("failure") is not None:
            totals["failures"] += 1
        elif case.find("error") is not None:
            totals["errors"] += 1
        elif case.find("skipped") is not None:
            totals["skipped"] += 1
            node = case.find("skipped")
            reason = (node.get("message") or (node.text or "").strip() or "annotated @Ignore upstream (no reason in source)")
            reason = reason.splitlines()[0][:160]
            skipped[(case.get("classname"), reason)].append(case.get("name"))
        else:
            totals["passed"] += 1

print("=" * 72)
print(
    "JUNIT RESULTS: {tests} tests, {passed} passed, {failures} failed, "
    "{errors} errors, {skipped} skipped".format(
        tests=totals["tests"], passed=totals["passed"], failures=totals["failures"],
        errors=totals["errors"], skipped=totals["skipped"]))
print("SKIPPED TESTS (class: count - reason):")
for (cls, reason), names in sorted(skipped.items()):
    shown = ", ".join(names[:3]) + (", ..." if len(names) > 3 else "")
    print("  {}: {} skipped - {} [{}]".format(cls, len(names), reason, shown))
print("=" * 72)
sys.exit(1 if totals["failures"] or totals["errors"] or not totals["tests"] else 0)
