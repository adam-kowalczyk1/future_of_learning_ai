#!/bin/zsh
kill -STOP $1; trap "kill -CONT $1" EXIT INT TERM; shift
cd /Users/admin/future_of_learning_ai; .venv/bin/python -W ignore experiments/FLOWER/bieg.py "$@"
