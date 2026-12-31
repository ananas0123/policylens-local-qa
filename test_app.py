import io
import json
import threading
import unittest
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from http.server import ThreadingHTTPServer
from app import answer,retrieve,validate_selection,select_ollama,DOCS,Handler

class TestPolicyLens(unittest.TestCase):
    def test_refund(self):
        result=answer("How long does an approved refund take?")
        self.assertEqual(result["citations"][0]["id"],"RET-02")
        self.assertTrue("5 business days" in result["citations"][0]["quote"])
    def test_address(self):
        self.assertEqual(retrieve("Can I change my delivery address?")[0]["id"],"SHIP-02")
    def test_password(self):
        self.assertEqual(retrieve("How do I reset a forgotten password?")[0]["id"],"ACC-01")
    def test_abstain(self):
        result=answer("What is the weather in Oslo?")
        self.assertEqual(result["citations"],[])
        self.assertIn("No sufficiently relevant passage",result["notice"])
    def test_exact_quote(self):
        for c in answer("What is the damaged delivery reporting policy?")["citations"]:
            self.assertEqual(c["quote"],next(d["text"] for d in DOCS if d["id"]==c["id"]))
    def test_bad_model_output(self):
        candidates=retrieve("Can I change my delivery address?")
        for raw in ['{"selected":["FAKE"]}','{"selected":["SHIP-02","SHIP-02"]}','{"selected":[]}','{"selected":["SHIP-02"],"answer":"invented"}','not json']:
            with self.assertRaises(ValueError):
                validate_selection(raw,candidates)
    def test_mock_model_contract(self):
        candidates=retrieve("Can I change my delivery address?")
        def fake(req,timeout):
            self.assertEqual(req.full_url,"http://127.0.0.1:11434/api/chat")
            request=json.loads(req.data)
            self.assertEqual(request["stream"],False)
            self.assertEqual(request["format"]["type"],"object")
            return io.BytesIO(json.dumps({"message":{"content":json.dumps({"selected":["SHIP-02"]})}}).encode())
        result=select_ollama("Can I change my delivery address?",candidates,fake)
        self.assertEqual(result[0]["quote"],next(d["text"] for d in DOCS if d["id"]=="SHIP-02"))
    def test_model_fallback(self):
        def fake(q,c):
            raise ValueError("Invalid evidence")
        result=answer("Can I change my delivery address?","local",fake)
        self.assertEqual(result["mode"],"deterministic retrieval")
        self.assertIn("invalid output",result["notice"])
    def test_validation(self):
        for q in ["","   ",None,"x"*501]:
            with self.assertRaises(ValueError):
                answer(q)
        with self.assertRaises(ValueError):
            answer("question","cloud")
    def test_http(self):
        server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        root=f"http://127.0.0.1:{server.server_port}"
        try:
            self.assertIn(b"PolicyLens",urlopen(root+"/").read())
            self.assertEqual(len(json.load(urlopen(root+"/policies"))),9)
            payload=json.dumps({"question":"How long does an approved refund take?"}).encode()
            result=json.load(urlopen(Request(root+"/answer",data=payload,method="POST")))
            self.assertEqual(result["citations"][0]["id"],"RET-02")
            with self.assertRaises(HTTPError) as cm:
                urlopen(Request(root+"/answer",data=b"{}",method="POST"))
            self.assertEqual(cm.exception.code,400)
        finally:
            server.shutdown();server.server_close();thread.join()

if __name__=="__main__":
    unittest.main()
