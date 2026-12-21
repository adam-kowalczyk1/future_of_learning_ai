#!/bin/zsh
# ld.sh NAZWA KOMENDA... — jednorazowe zadanie launchd (bez dławienia procesów w tle); plist i log w logs/E30/ld
D=/Users/admin/future_of_learning_ai/logs/E30/ld; mkdir -p $D; n=pl.fol.e30.$1; f=$D/$n.plist; shift
c=$(printf '%s' "cd /Users/admin/future_of_learning_ai; export OMP_NUM_THREADS=1; $*" | sed 's/&/\&amp;/g; s/</\&lt;/g; s/>/\&gt;/g')
cat > $f <<X
<?xml version="1.0" encoding="UTF-8"?><!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd"><plist version="1.0"><dict><key>Label</key><string>$n</string><key>ProgramArguments</key><array><string>/bin/zsh</string><string>-c</string><string>$c</string></array><key>RunAtLoad</key><true/><key>ProcessType</key><string>Interactive</string><key>StandardErrorPath</key><string>$D/$n.err</string></dict></plist>
X
launchctl bootout gui/$(id -u)/$n 2>/dev/null; launchctl bootstrap gui/$(id -u) $f
