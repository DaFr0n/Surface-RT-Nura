#!/bin/sh
# Download the Surface RT kernel patches into patches/.
# Needs curl and b4 (pip install b4).
set -eu

cd "$(dirname "$0")/../patches"
rm -f ./*.patch ./*.mbx

CB=https://codeberg.org/libre-tegra/linux

get() {
	echo "-> $1"
	curl -fsSL --retry 3 -o "$1" "$2"
}

# libre-tegra PR #10 (without its v1 PMC commit, replaced by v2 below)
get 0001-regulator-tps65910-keep-external-control-of-always-on-rails.patch \
	"$CB/commit/1f2589b9130e38417c33d2036a8f922b9b4c2638.patch"
get 0002-ARM-tegra-add-CFI-type-hashes-to-sleep-functions.patch \
	"$CB/commit/e5ff31c2a828e30ce682d265c113158e0878449f.patch"

# PMC LP1 power-good fix, v2 as posted to linux-tegra on 2026-12-18
echo "-> 0003 (b4)"
b4 -q am --no-cover -n 0003-pmc -o . \
	20261217-tegra-pmc-lp1-cpu-good-time-v2-1-c654a2177d71@proton.me
mv 0003-pmc.mbx 0003-soc-tegra-pmc-Tegra30-LP1-power-good-time-in-CLK_M-cycles.patch

get 0004-ARM-dts-tegra30-surface-rt-use-LP1-for-system-suspend.patch \
	"$CB/commit/23bbd5f43e5661cde8f953b858e0c537389dd4df.patch"

# libre-tegra PR #12: vdd_cover + vddio_1v8_sen always on, panel from pll_d
get 0005-ARM-tegra-surface-rt-cover-supplies-and-panel-clock.patch \
	"$CB/pulls/12.patch"

ls -l ./*.patch
