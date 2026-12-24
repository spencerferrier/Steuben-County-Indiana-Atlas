#!/bin/sh
# Build the page into docs/, which GitHub Pages serves. Every chapter is in it, the Potawatomi chapter too.
set -e; cd "$(dirname "$0")"
sh build.sh; rm -rf ../docs; cp -r dist ../docs; touch ../docs/.nojekyll
