#!/bin/bash
curl -sg "https://openaccess-api.clevelandart.org/api/artworks/?q=$(python3 -c "import urllib.parse,sys;print(urllib.parse.quote(sys.argv[1]))" "$1")&cc0=1&has_image=1&limit=${2:-8}" | python3 -c "
import json,sys
for o in json.load(sys.stdin).get('data',[]):
  c=o.get('creators') or [{}]
  print('CMA',o['id'],'|',o['title'][:80],'|',c[0].get('description','')[:50],'|',o.get('creation_date'))"
