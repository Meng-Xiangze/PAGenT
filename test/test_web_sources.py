import os
import tempfile
import unittest
from unittest.mock import patch
from polymer_mechanism_agent import session, web_sources as web

URL='https://publisher.example.org/article'
GOOD=('The reaction of the isolated polymer radical is described in the text. '
      'The paper labels intermediate R2 before beta scission. This excerpt is not a figure.')


class PublicWeb(unittest.TestCase):
    def test_opt_in_separate_from_deepseek(self):
        with patch.dict(os.environ, {'TAVILY_API_KEY':'','DEEPSEEK_API_KEY':'not-a-search-key'}):
            self.assertNotIn('web_search',[t['function']['name'] for t in session.tool_definitions({})])
            self.assertEqual(web.search_public_web('PMMA')["status"],'not_configured')
        with patch.dict(os.environ, {'TAVILY_API_KEY':'test'}):
            self.assertIn('read_source',[t['function']['name'] for t in session.tool_definitions({})])

    def test_minimal_search_results_are_not_source_evidence(self):
        obj={'results':[{'url':URL+'#sec','title':'Article','content':'Excerpt'},
                        {'url':URL,'title':'Same'}, {'url':'http://localhost/a'}]}
        with patch.object(web,'_post',return_value=(obj,None)) as send:
            answer=web.search_public_web('public article R2')
        self.assertEqual(len(answer['results']),1)
        self.assertEqual(answer['results'][0]['evidence_level'],'search_snippet_only')
        self.assertFalse(send.call_args.args[1]['include_raw_content'])

    def test_focus_is_local_no_images_or_structure_claim(self):
        with patch.object(web,'_post',return_value=({'results':[{'url':URL,'raw_content':GOOD}]},None)) as send:
            obtained=web.read_public_source(URL,'R2')
        self.assertEqual(obtained['focus_status'],'candidate_excerpt')
        self.assertIn('R2',obtained['excerpt'])
        self.assertFalse(obtained['figures_inspected'])
        self.assertNotIn('query',send.call_args.args[1])

    def test_numbered_figure_is_text_evidence_only(self):
        data={'results':[{'url':URL,'raw_content':GOOD+' Figure 3 labels the radical.',
                          'images':[URL+'/figure3.png','http://localhost/x']}]}
        with patch.object(web,'_post',return_value=(data,None)):
            reply=web.read_public_source(URL,'Figure 3')
        self.assertEqual(reply['focus_status'],'candidate_excerpt')
        self.assertEqual(reply['candidate_image_links'],[URL+'/figure3.png'])
        self.assertFalse(reply['figures_inspected'])

    def test_readable_source_without_requested_evidence(self):
        with patch.object(web,'_post',return_value=({'results':[{'url':URL,'raw_content':GOOD}]},None)):
            reply=web.read_public_source(URL,'R10')
        self.assertEqual((reply['status'],reply['focus_status'],reply['excerpt']),('extracted','not_located',None))

    def test_soft_block_and_spam_cannot_be_used_as_evidence(self):
        examples=[('Checking your browser. Enable JavaScript and cookies. Cloudflare Ray ID',
                   'suspected_challenge'),
                  ('This domain is for sale. Related Searches and sponsored listings.',
                   'unreliable_body'),
                  ('search spam\nsearch spam\nsearch spam\nsearch spam','unreliable_body')]
        for body,want in examples:
            with patch.object(web,'_post',return_value=({'results':[{'url':URL,'raw_content':body}]},None)):
                reply=web.read_public_source(URL)
            self.assertEqual(reply['status'],want)
            self.assertNotIn('excerpt',reply)

    def test_per_source_failure_not_masked_by_http_success(self):
        data={'failed_results':[{'url':URL,'error':'paywall; subscription required'}]}
        with patch.object(web,'_post',return_value=(data,None)):
            reply=web.read_public_source(URL)
        self.assertEqual(reply['status'],'paywall')
        self.assertNotIn('excerpt',reply)

    def test_public_only_and_no_credential_forward(self):
        with patch.object(web,'_post') as send:
            for url in ('file:///tmp/a','http://localhost/x','http://169.254.169.254/x',
                        'https://127.1/x','https://user:pw@example.org/x',
                        'https://site.example.org/x?token=secret','https://site.example.org\\evil'):
                self.assertEqual(web.read_public_source(url)['status'],'invalid_public_url')
            self.assertEqual(web.search_public_web('use tvly-abcdef0123456')['status'],'invalid_query')
        send.assert_not_called()

    def test_session_read_is_non_mutating_and_standard(self):
        state={'task_digest':'current'}
        with tempfile.TemporaryDirectory() as root, patch.object(web,'_post',return_value=({'results':[]},None)):
            output=session.execute(root,state,'web_search',{'query':'PTFE'},'id')
        self.assertEqual(output['status'],'no_results')
        self.assertEqual(state,{'task_digest':'current'})


if __name__=='__main__':
    unittest.main()
