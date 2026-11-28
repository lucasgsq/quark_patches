# Quark Wi-Fi MAC randomization for LineageOS 18.1

The kernel patch reopens the client session after a MAC change so the
association uses the selected address. The Wi-Fi service patch skips the
initial interface MAC change on Quark and retains the initial globally
administered unicast address for factory-MAC restoration if the HAL
returns null. The resource overlay exposes the per-network setting.

Apply the kernel patch to `kernel/motorola/apq8084` (A11+KSU), and the
service patch to `frameworks/opt/net/wifi` (LineageOS 18.1). The overlay
targets `com.android.wifi.resources` and must be installed as a vendor
overlay. All three changes are required. Use clean checkouts or inspect
`git apply --check` before applying to an existing worktree.

The instrumented implementation was tested on an XT1225 with a Galaxy
hotspot at 2.4 and 5 GHz. The tests covered association with both MAC
modes, restoration of the provisioned factory address, and persistence
of the per-network randomized address across reboot at 2.4 GHz.

This branch packages the changes for review. The default build and the
Android 12 sources require separate integration and validation.
