import datetime as dt, json, unittest
from live_news import *

NOW=dt.datetime(2027,1,1,15,tzinfo=dt.timezone.utc)
def article(pub,slug,title="Iran and Qatar agree to renew regional trade discussions",summary="Officials announce a new round of regional trade discussions following an agreement between Iran and Qatar.",author="Staff"):
 url=f"https://{pub.lower()}.example/news/{slug}"
 return {"publisher":pub,"url":url,"key":canonical(url),"title":title,"summary":summary,"author":author,"published":NOW.isoformat()}
def record(pair,title="Iran and Qatar agree to renew regional trade discussions"):
 return {"pair_id":pair,"independent_and_corroborated":True,"title_ku":"ئێران و قەتەر ڕێککەوتن","body_ku":"بە پێی ڕاپۆرتەکان گفتوگۆی بازرگانی نوێ دەکرێتەوە.","title_fa":"توافق ایران و قطر","body_fa":"بر اساس گزارش‌ها، گفت‌وگوهای تجاری از سر گرفته می‌شود.","title_en":title,"body_en":"Two publishers reported agreement to renew trade discussions."}
class MonitorTest(unittest.TestCase):
 def setUp(self):
  self.feed={"version":1,"items":[]};self.state={"attempted":{}}
  self.a=article("One","trade");self.b=article("Two","trade")
 def test_rss_timestamps_and_urls(self):
  raw=b"""<rss><channel><item><title>Iran and Qatar trade discussions</title><description>New trade meeting reported.</description><link>https://www.example.org/news/iran</link><pubDate>Fri, 01 Jan 2027 14:55:00 GMT</pubDate></item><item><title>Iran trade story</title><description>Old item</description><link>https://example.org/news/old</link><pubDate>Tue, 29 Dec 2026 10:00:00 GMT</pubDate></item><item><title>Iran trade story</title><description>External invalid URL</description><link>https://spoofexample.org/news/false</link><pubDate>Fri, 01 Jan 2027 14:55:00 GMT</pubDate></item></channel></rss>"""
  rows=parse_feed(raw,"Test",("example.org",),NOW)
  self.assertEqual(len(rows),1)
  self.assertEqual(rows[0]["publisher"],"Test")
 def test_pairs_require_two_publishers_and_avoid_wire_duplicate(self):
  self.assertEqual(len(candidate_pairs([self.a,self.b],self.feed,self.state)),1)
  same=dict(self.b,publisher="One");self.assertFalse(candidate_pairs([self.a,same],self.feed,self.state))
  a=dict(self.a,author="Reuters");b=dict(self.b,author="Reuters")
  self.assertFalse(candidate_pairs([a,b],self.feed,self.state))
  self.assertFalse(candidate_pairs([self.a,self.b],self.feed,{"attempted":{pair_id(self.a,self.b):NOW.isoformat()}}))
 def test_merge_and_dedup(self):
  pairs=candidate_pairs([self.a,self.b],self.feed,self.state)
  n=record(pairs[0]["pair_id"])
  result,count=merge_news({"news":[n]},pairs,self.feed);self.assertEqual(count,1)
  self.assertEqual(result["items"][0]["source1"],self.a["url"])
  self.assertEqual(result["items"][0]["source2"],self.b["url"])
  self.assertEqual(merge_news({"news":[n]},pairs,result)[1],0)
  self.assertEqual(self.feed["items"],[])
 def test_invalid_output_rejected(self):
  pairs=candidate_pairs([self.a,self.b],self.feed,self.state);n=record(pairs[0]["pair_id"])
  for bad in (dict(n,independent_and_corroborated=False),dict(n,pair_id="fake"),dict(n,body_ku="https://untrusted.invalid"),dict(n,body_ku=""),dict(n,body_en="<script>")):
   self.assertEqual(merge_news({"news":[bad]},pairs,self.feed)[1],0)
 def test_rolling_limit(self):
  feed={"version":1,"items":[{"id":f"old-{i}",**{k:"Old content" for k in LANG_FIELDS},"source1":f"https://old.example/{i}","source2":f"https://other.example/{i}"} for i in range(100)]}
  pairs=candidate_pairs([self.a,self.b],feed,self.state)
  result,count=merge_news({"news":[record(pairs[0]["pair_id"])]},pairs,feed)
  self.assertEqual(count,1);self.assertEqual(len(result["items"]),100)
  self.assertEqual(result["items"][0]["id"],"old-1");self.assertEqual(len(feed["items"]),100)
  self.assertLess(len(encode(result)),MAX_FEED+1)
 def test_day_rollover(self):
  s=new_state({"day":"2026-12-31","used":12,"attempted":{"pair":NOW.isoformat()},"cooldown":""},NOW)
  self.assertEqual(s["used"],0);self.assertIn("pair",s["attempted"])
 def test_existing_feed_structure(self):
  self.assertEqual(verify_feed(self.feed),self.feed)
  with self.assertRaises(RuntimeError):verify_feed({"version":2,"items":[]})
if __name__=="__main__":unittest.main()
