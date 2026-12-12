#!/bin/bash
# Uruchamiane przez AWS przy pierwszym starcie maszyny. Bezpiecznik: po LIMIT_MIN minutach maszyna sama się wyłącza,
# a przy instance-initiated-shutdown-behavior=terminate wyłączenie = USUNIĘCIE maszyny i dysku (DeleteOnTermination).
LIMIT_MIN=__LIMIT_MIN__
shutdown -h +$LIMIT_MIN "E14: bezpiecznik czasu ($LIMIT_MIN min)"
echo "bezpiecznik: wyłączenie za $LIMIT_MIN min od $(date -u)" > /var/log/e14_bezpiecznik.log
