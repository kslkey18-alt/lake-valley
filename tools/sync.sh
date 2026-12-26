#!/bin/sh
# copy sources and page data to the shared folder (build/ stays local)
D=/mnt/project-files/lake-valley; mkdir -p $D
for d in js tools verify data licenses app native intro; do mkdir -p $D/$d; cp -r $d/. $D/$d/; done
cp index.html play.html style.css title.woff2 poster.jpg README.md $D/; rm -rf /mnt/project-files/lake-valley/tools/__pycache__
