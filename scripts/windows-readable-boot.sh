#!/bin/sh
# windows-readable-boot.sh <image>: change partition 1 from "EFI system
# partition", which Windows refuses to open, to an ordinary FAT partition.
# Only the partition table changes, never the files.
set -eu

img=$(readlink -f "$1")
field() { sudo sfdisk -J "$img" | jq -r "$1"; }
upper() { tr '[:lower:]' '[:upper:]'; }

label=$(field .partitiontable.label)
type=$(field '.partitiontable.partitions[0].type' | upper)
echo "boot partition: $label, type $type"

case "$label $type" in
"gpt C12A7328-F81F-11D2-BA4B-00A0C93EC93B")
	new=EBD0A0A2-B9E5-4433-87C0-68B6B72699C7   # Microsoft basic data
	sudo sfdisk -q --part-type "$img" 1 "$new"
	sudo sfdisk -q --part-attrs "$img" 1 LegacyBIOSBootable ;;
"dos EF")
	new=C   # FAT32
	sudo sfdisk -q --part-type "$img" 1 "$new"
	sudo sfdisk -q --activate "$img" 1 ;;
*)
	echo "not an EFI system partition: left as it is"
	exit 0 ;;
esac

now=$(field '.partitiontable.partitions[0].type' | upper)
[ "$now" = "$new" ] || { echo "error: the type is still $now" >&2; exit 1; }
sudo sfdisk --verify "$img"
echo "boot partition: now type $now"
