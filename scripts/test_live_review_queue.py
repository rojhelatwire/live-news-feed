import unittest
from test_live_news import article, NOW
from live_review_queue import queue_update
class QueueTest(unittest.TestCase):
 def setUp(self):
  self.queue={"version":1,"kind":"unverified_review_queue","pairs":[]}
  self.feed={"version":1,"items":[]}
  self.rows=[article("One","trade"),article("Two","trade")]
 def test_only_real_new_pairs_make_event(self):
  self.assertEqual(queue_update(self.rows[:1],self.feed,self.queue,NOW),(self.queue,0))
  new,count=queue_update(self.rows,self.feed,self.queue,NOW)
  self.assertEqual(count,1)
  self.assertEqual(queue_update(self.rows,self.feed,new,NOW),(new,0))
 def test_queue_does_not_store_claims_or_mutate_feed(self):
  new,count=queue_update(self.rows,self.feed,self.queue,NOW)
  self.assertEqual(["published","publisher","url"],sorted(new["pairs"][0]["sources"][0]))
  self.assertEqual([],self.queue["pairs"])
  self.assertEqual([],self.feed["items"])
  self.assertEqual("unverified_review_queue",new["kind"])
 def test_exclude_same_publisher(self):
  self.rows[1]["publisher"]=self.rows[0]["publisher"]
  self.assertEqual(queue_update(self.rows,self.feed,self.queue,NOW)[1],0)
if __name__=="__main__":unittest.main()
