#!/usr/bin/env bash
# Print the latest version of a Red Hat AI product that has published docs on docs.redhat.com.
#
# Usage: latest_version.sh rhoai|rhaii
#
# The docs site returns 200 for a published version and 404 otherwise. The script starts
# from a version known to be published and probes the next minor and the next major
# version until neither exists.
set -euo pipefail

case "${1:-}" in
  rhoai) slug=red_hat_openshift_ai ;;
  rhaii) slug=red_hat_ai_inference ;;
  *) echo "usage: $0 rhoai|rhaii" >&2; exit 2 ;;
esac

base="https://docs.redhat.com/en/documentation/$slug"
known=3.6   # published for both products as of 2026-12

status() {
  curl -Ls -o /dev/null -w '%{http_code}' --max-time 10 "$base/$1" || true
}

exists() {
  local code
  code=$(status "$1")
  if [ "$code" = 000 ]; then code=$(status "$1"); fi   # retry a timeout once
  [ "$code" = 200 ]
}

if ! exists "$known"; then
  echo "error: $base/$known did not return 200. Check the network, or update 'known' in $0" >&2
  exit 1
fi

v=$known
while :; do
  major=${v%%.*}
  minor=${v#*.}
  if exists "$major.$((minor + 1))"; then
    v="$major.$((minor + 1))"
  elif exists "$((major + 1)).0"; then
    v="$((major + 1)).0"
  else
    break
  fi
done
echo "$v"
