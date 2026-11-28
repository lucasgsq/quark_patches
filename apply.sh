#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C

root=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
package="$root/vendor/quark_patches"
variant=${1:?Pass A11+KSU or A12+}
case "$variant" in A11+KSU|A12+) ;; *) exit 2 ;; esac

paths=(device/lineage/sepolicy device/qcom/sepolicy-legacy
       hardware/qcom-caf/apq8084/media hardware/qcom-caf/apq8084/display system/sepolicy)
names=(device_lineage_sepolicy device_qcom_sepolicy
       hardware_qcom_media hardware_qcom_display system_sepolicy)
plan="$package/series/$variant/bases.txt"
pending=()
for i in "${!paths[@]}"; do
    project="$root/${paths[i]}"
    base=$(sed -n "$((i + 1))p" "$plan")
    patch="$package/series/$variant/${names[i]}.patch"
    if [[ $(git -C "$project" rev-parse HEAD) != "$base" ]]; then
        echo "Quark patches: unexpected revision in ${paths[i]}. Sync the manifest first." >&2
        exit 1
    fi
    if git -C "$project" apply --reverse --check "$patch" 2>/dev/null; then
        continue
    fi
    git -C "$project" apply --check "$patch"
    pending+=("$i")
done
for i in "${pending[@]}"; do
    git -C "$root/${paths[i]}" apply "$package/series/$variant/${names[i]}.patch"
done
