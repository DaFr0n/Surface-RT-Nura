#!/bin/sh
# Apply the Surface RT changes to a pmaports checkout.
# Usage: scripts/apply.sh /path/to/pmaports
set -eu

REPO=$(cd "$(dirname "$0")/.." && pwd)
PMAPORTS=$(cd "$1" && pwd)
KDIR="$PMAPORTS/device/testing/linux-postmarketos-grate"
KCONFIG="$KDIR/config-postmarketos-grate.armv7"

[ -f "$KDIR/APKBUILD" ] || { echo "no kernel package at $KDIR" >&2; exit 1; }
ls "$REPO"/patches/*.patch >/dev/null 2>&1 || {
	echo "no patches; run scripts/fetch-patches.sh first" >&2; exit 1; }

# 1. Kernel patches: downloaded ones (patches/) then our own
#    (patches/local/), copied in and listed in source=, pkgrel bumped
#    Device tree additions (dts/*.dtsi) are appended to the Surface RT
#    board files in prepare(), which needs no patch context.
cp "$REPO"/patches/*.patch "$REPO"/patches/local/*.patch "$REPO"/dts/*.dtsi "$KDIR/"
python3 - "$KDIR/APKBUILD" $( (cd "$REPO/patches" && ls ./*.patch; cd local && ls ./*.patch; cd ../../dts && ls ./*.dtsi) | sed 's|^\./||' | sort) <<'EOF'
import os, re, sys
path, names = sys.argv[1], sys.argv[2:]
s = open(path).read()
m = re.search(r'^source="(.*?)"', s, re.S | re.M)
body = m.group(1)
add = "".join(f"\t{n}\n" for n in names if n not in body)
s = s[:m.start(1)] + body.rstrip("\n") + "\n" + add + s[m.end(1):]
if any(n.endswith(".dtsi") for n in names) and "surface-rt-dtsi" not in s:
    hook = """
	# surface-rt-dtsi: append Surface-RT-Nura's dts/*.dtsi to the board files
	for _f in "$srcdir"/surface-rt-*.dtsi; do
		_n=0
		for _d in arch/arm/boot/dts/nvidia/tegra30-microsoft-surface-rt*.dts; do
			[ -e "$_d" ] || continue
			cat "$_f" >> "$_d"; _n=$((_n + 1))
		done
		[ "$_n" -gt 0 ] || { echo "no Surface RT board file for $_f"; return 1; }
	done
"""
    s, k = re.subn(r"(prepare\(\) \{\n\tdefault_prepare\n)", lambda r: r.group(1) + hook, s, count=1)
    assert k == 1, "prepare() not found in the kernel APKBUILD"
# Every build gets a higher pkgrel than the last (BUILD_NUMBER is the CI
# run number), so `apk add` on an installed Surface always sees an upgrade.
bump = int(os.environ.get("BUILD_NUMBER", "1"))
s = re.sub(r"^pkgrel=(\d+)", lambda r: f"pkgrel={int(r.group(1)) + bump}", s, count=1, flags=re.M)
open(path, "w").write(s)
EOF

# 2. Kernel config fragment
grep -E '^(CONFIG_[A-Za-z0-9_]+=.*|# CONFIG_[A-Za-z0-9_]+ is not set)$' \
	"$REPO/config/linux-postmarketos-grate.fragment" |
while IFS= read -r line; do
	case $line in
	"# "*) key=${line#"# "}; key=${key%% *} ;;
	*) key=${line%%=*} ;;
	esac
	sed -i -e "/^$key=/d" -e "/^# $key is not set\$/d" "$KCONFIG"
	echo "$line" >> "$KCONFIG"
done

# 3. Our own packages (surface-rt-tweaks, mesa-grate, ...)
for pkg in "$REPO"/packages/*/; do
	name=$(basename "$pkg")
	rm -rf "$PMAPORTS/main/$name"
	cp -r "$pkg" "$PMAPORTS/main/$name"
done
# tools/surface-rt-update is also downloaded on its own (README), so it
# lives there once and is copied into the package here.
cp "$REPO/tools/surface-rt-update" "$PMAPORTS/main/surface-rt-tweaks/"

echo "== kernel APKBUILD =="
grep -nE '^(pkgrel|source)=|\.patch$' "$KDIR/APKBUILD"
echo "== kernel config =="
sed -n -E -e 's/^(CONFIG_[A-Za-z0-9_]+)=.*/\1/p' \
	-e 's/^# (CONFIG_[A-Za-z0-9_]+) is not set$/\1/p' \
	"$REPO/config/linux-postmarketos-grate.fragment" |
while read -r key; do grep -E "^($key=|# $key is not set$)" "$KCONFIG" || true; done
