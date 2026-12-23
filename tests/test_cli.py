import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
ASOF="2090-01-10T00:00:00Z"
EX=ROOT/"examples"

class CLI(unittest.TestCase):
    def run_cli(self, command, *args, code=0):
        proc=subprocess.run([sys.executable,str(ROOT/"studio.py"),"--as-of",ASOF,command,*map(str,args)],
                            cwd=ROOT, capture_output=True,text=True)
        self.assertEqual(proc.returncode,code,proc.stderr)
        return json.loads(proc.stdout) if code==0 else proc.stderr

    def test_validate_prompt_and_post(self):
        c=EX/"generation-campaign.json"
        self.assertTrue(self.run_cli("validate",c)["active"])
        self.assertEqual(len(self.run_cli("prompt",c,EX/"idea.json")["prompts"]),3)
        self.assertTrue(self.run_cli("check-post",c,EX/"post.json")["checks_passed"])

    def test_roi(self):
        result=self.run_cli("roi",EX/"generation-campaign.json",EX/"performance.json")
        self.assertEqual(result["modeled_net_if_accepted"],"5.40")
        self.assertIsNone(result["paid_net_amount"])
        self.assertIsNone(result["realized_profit"])

    def test_reject_generation(self):
        self.assertIn("rights",self.run_cli("prompt",EX/"clipping-campaign.json",EX/"idea.json",code=2))

    def test_manifest(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t); (p/"authorized-source.mp4").touch(); (p/"out").mkdir()
            dest=p/"manifest.json"
            self.run_cli("plan-clips",EX/"clipping-campaign.json",EX/"clips.json",dest)
            clip=json.loads(dest.read_text())["clips"][0]
            self.assertEqual(clip["duration"],12)
            self.run_cli("plan-clips",EX/"clipping-campaign.json",EX/"clips.json",dest,code=2)

    def test_relative_submission_deadline_and_first_hashtag(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)
            c=json.loads((EX/"generation-campaign.json").read_text())
            c.update(first_required_hashtag="#ExampleCampaign",submission_window_minutes=30)
            campaign_file=p/"c.json"; campaign_file.write_text(json.dumps(c))
            b=json.loads((EX/"post.json").read_text())
            b.update(post_time="2090-01-09T23:15:00Z",submitted_at="2090-01-10T00:00:00Z")
            candidate=p/"b.json"; candidate.write_text(json.dumps(b))
            self.assertIn("allowed time",self.run_cli("check-post",campaign_file,candidate,code=2))
            b["post_time"]="2090-01-09T23:45:00Z"
            b["caption"]="#Other "+b["caption"]
            candidate.write_text(json.dumps(b))
            self.assertIn("first required hashtag",self.run_cli("check-post",campaign_file,candidate,code=2))
            b["caption"]=b["caption"].removeprefix("#Other ")
            candidate.write_text(json.dumps(b))
            self.assertEqual(self.run_cli("check-post",campaign_file,candidate)["submission_status"],"declared checked")

    def test_account_minimum(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)
            c=json.loads((EX/"generation-campaign.json").read_text())
            c.update(min_account_followers=100,min_account_age_days=30)
            campaign_file=p/"c.json"; campaign_file.write_text(json.dumps(c))
            b=json.loads((EX/"idea.json").read_text()); candidate=p/"b.json"
            candidate.write_text(json.dumps(b))
            self.assertIn("account_followers",self.run_cli("prompt",campaign_file,candidate,code=2))
            b.update(account_followers=101,account_age_days=31)
            candidate.write_text(json.dumps(b))
            self.assertEqual(self.run_cli("prompt",campaign_file,candidate)["type"],"generation-plan")

    def test_reject_path_escape(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t); b=json.loads((EX/"clips.json").read_text())
            b["clips"][0]["input"]="../secret.mp4"
            req=p/"req.json"; req.write_text(json.dumps(b))
            self.assertIn("traversal", self.run_cli("plan-clips",EX/"clipping-campaign.json",req,p/"manifest.json",code=2))

if __name__=="__main__": unittest.main()
