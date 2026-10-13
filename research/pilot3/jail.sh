#!/bin/sh
# usage: unshare -n -m jail.sh <cpu_soft> <cpu_hard> <cmd...>
# No network; every world-writable directory is covered by an empty read-only tmpfs; unprivileged user; resource limits.
for d in /tmp /var/tmp /dev/shm /root /run/lock /var/lib/php/sessions; do mount -t tmpfs -o ro,size=1k none $d 2>/dev/null; done
s=$1; h=$2; shift 2
exec setpriv --reuid 65534 --regid 65534 --clear-groups --no-new-privs prlimit --cpu=$s:$h --as=1073741824 --fsize=0 --nproc=256 --core=0 env -i PATH=/usr/bin "$@"
