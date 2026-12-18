#!/bin/sh
cd "$(dirname "$0")" || exit 1
sh run.sh --vfs examples/min.json --script examples/config.txt
sh run.sh --vfs examples/min.json --script examples/missing.txt
sh run.sh --vfs examples/min.json --script examples/vfs.txt
sh run.sh --vfs examples/files.json --script examples/vfs.txt
sh run.sh --vfs examples/deep.json --script examples/vfs.txt
sh run.sh --vfs examples/min.json --script examples/exit.txt
