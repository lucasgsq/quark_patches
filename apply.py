import subprocess
import sys
from pathlib import Path

PACKAGE = Path(__file__).resolve().parent
ROOT = PACKAGE.parent.parent
PROJECTS = {
    "device_lineage_sepolicy": "device/lineage/sepolicy",
    "device_qcom_sepolicy": "device/qcom/sepolicy-legacy",
    "hardware_qcom_media": "hardware/qcom-caf/apq8084/media",
    "hardware_qcom_display": "hardware/qcom-caf/apq8084/display",
    "system_sepolicy": "system/sepolicy",
}


def main(variant):
    if variant not in ("A11+KSU", "A12+"):
        raise SystemExit("Expected A11+KSU or A12+")
    series = PACKAGE / "series" / variant
    projects = PROJECTS.copy()
    if variant == "A11+KSU":
        projects.update({
            "hardware_ril": "hardware/ril",
            "packages_modules_IPsec": "packages/modules/IPsec",
            "packages_services_Telephony": "packages/services/Telephony",
            "external_selinux": "external/selinux",
            "frameworks_base": "frameworks/base",
            "frameworks_av": "frameworks/av",
        })
    bases = (series / "bases.txt").read_text().splitlines()
    if len(bases) != len(projects):
        raise SystemExit("Quark patches: invalid base list")
    pending = []
    for (name, path), base in zip(projects.items(), bases):
        git = ["git", "-C", str(ROOT / path)]
        head = subprocess.check_output(git + ["rev-parse", "HEAD"], text=True).strip()
        if head != base:
            raise SystemExit(f"Quark patches: unexpected revision in {path}. Sync the manifest.")
        patch = str(series / (name + ".patch"))
        apply = git + ["apply"]
        if subprocess.run(apply + ["--reverse", "--check", patch],
                          capture_output=True).returncode == 0:
            continue
        subprocess.run(apply + ["--check", patch], check=True)
        pending.append((apply, patch))
    for apply, patch in pending:
        subprocess.run(apply + [patch], check=True)


if __name__ == "__main__":
    main(sys.argv[1])
