#!/usr/bin/env python3
"""Collect genuine candidate source pairs for independent editorial review.

No paid AI API, no API key, no publication to feed.json. An update to the
dedicated draft PR signals that there is real new evidence to review.
"""
import base64, datetime as dt, os, sys
from live_news import (API, REPO, ApiError, now_utc, date, request, get_file,
                       verify_feed, collect, candidate_pairs, encode)
BRANCH="live-review-queue"
FILE="review-queue.json"
MAX_PAIRS=90

def get_queue(token):
 r=request(API+FILE+"?ref="+BRANCH,token=token,github=True)
 if r.get("encoding")!="base64":raise RuntimeError("Unexpected queue encoding")
 import json
 value=json.loads(base64.b64decode(r["content"]))
 if value.get("version")!=1 or value.get("kind")!="unverified_review_queue" or not isinstance(value.get("pairs"),list):raise RuntimeError("Unexpected queue format")
 return value,r["sha"]

def queue_update(articles,feed,queue,now):
 old=[p for p in queue["pairs"] if isinstance(p,dict) and date(p.get("queued_at","")) and date(p["queued_at"])>now-dt.timedelta(hours=24)]
 seen={p["pair_id"]:p["queued_at"] for p in old if "pair_id" in p}
 pairs=candidate_pairs(articles,feed,{"attempted":seen})
 if not pairs:return queue,0
 # Public branch stores references only. Never copy or publish unverified claims.
 # The main publication file is NOT updated by this script.
 for pair in pairs:
  old.append({"pair_id":pair["pair_id"],"queued_at":now.isoformat(),
              "sources":[{k:report[k] for k in ("publisher","published","url")}
                         for report in pair["reports"]]})
 return {"version":1,"kind":"unverified_review_queue","pairs":old[-MAX_PAIRS:]},len(pairs)

def main():
 now=now_utc()
 if "--check" in sys.argv:
  rows=collect(now);print(f"RSS connectivity: {len(rows)} relevant public excerpts; no writes.");return
 if os.environ.get("GITHUB_REPOSITORY")!=REPO:raise RuntimeError("Unexpected repository")
 token=os.environ.get("GITHUB_TOKEN")
 if not token:raise RuntimeError("Missing GITHUB_TOKEN")
 feed,_=get_file("feed.json",token);verify_feed(feed)
 queue,sha=get_queue(token)
 articles=collect(now)
 result,count=queue_update(articles,feed,queue,now)
 if not count:print("No new candidate sources; no review event or write.");return
 payload={"message":f"Queue {count} new source pairs for editorial review (not publication)",
          "content":base64.b64encode(encode(result)).decode(),
          "sha":sha,"branch":BRANCH}
 request(API+FILE,"PUT",payload,token,True)
 print(f"Queued {count} candidate source pairs on the review branch; site feed unchanged.")
if __name__=="__main__":
 try:main()
 except (ApiError,OSError,RuntimeError,ValueError,KeyError) as err:
  print(f"Review monitor stopped without further writes ({type(err).__name__}).",file=sys.stderr)
  sys.exit(1)
