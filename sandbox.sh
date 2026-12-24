#!/bin/sh
# usage: sandbox.sh VENV WORKDIR command...   No network, no home directory, only WORKDIR is writable.
venv=$1; work=$2; shift 2
exec bwrap --unshare-all --die-with-parent --new-session --clearenv \
  --ro-bind /usr /usr --symlink usr/lib /lib --symlink usr/lib64 /lib64 --symlink usr/bin /bin \
  --ro-bind-try /etc/alternatives /etc/alternatives --proc /proc --dev /dev --tmpfs /tmp --ro-bind "$venv" "$venv" --bind "$work" /work --chdir /work \
  --setenv PATH "$venv/bin:/usr/bin" --setenv HOME /tmp --setenv PYTHONDONTWRITEBYTECODE 1 --setenv LANG C.UTF-8 --setenv OMP_NUM_THREADS 1 --setenv OPENBLAS_NUM_THREADS 1 \
  prlimit --as=8000000000 --cpu=60 -- "$@"
