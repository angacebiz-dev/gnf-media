#!/bin/bash
curl -sg -H "AIC-User-Agent: GNF" "https://api.artic.edu/api/v1/artworks/search?q=$(python3 -c "import urllib.parse,sys;print(urllib.parse.quote(sys.argv[1]))" "$1")&query[term][is_public_domain]=true&fields=id,title,artist_title,date_display,image_id&limit=12" | python3 -c "
import json,sys
for o in json.load(sys.stdin).get('data',[]):
  if o.get('image_id'): print('AIC',o['id'],'|',o['title'][:80],'|',(o.get('artist_title') or '')[:30],'|',o['date_display'])"
