"""
Unit and integration tests for natural language input processing:
Verifies handling of complex multi-intent requests:
"Get current happenings regarding CJP protest with bullet points and save it in a word docx file and send it to pranav cceb"
"""

import os
import unittest
from unittest.mock import MagicMock

from core.command_planner import (
    plan_command,
    needs_model,
    compile_customer_intent_workflow,
    _ALLOWED
)
from core.orchestrator import Orchestrator


class TestInputLanguageProcessing(unittest.TestCase):

    def setUp(self):
        self.cmd = "Get current happenings regarding CJP protest with bullet points and save it in a word docx file and send it to pranav cceb"

    def test_allowed_actions_includes_save_docx(self):
        self.assertIn("save_docx", _ALLOWED)

    def test_needs_model_recognizes_complex_request(self):
        steps = plan_command(self.cmd)
        self.assertTrue(needs_model(self.cmd, steps))

    def test_fallback_heuristic_planner(self):
        steps = plan_command(self.cmd)
        self.assertTrue(len(steps) >= 4)
        
        actions = [s["action"] for s in steps]
        self.assertIn("save_docx", actions)
        self.assertIn("launch_app", actions)
        self.assertIn("type", actions)

        # Target checks
        docx_step = next(s for s in steps if s["action"] == "save_docx")
        self.assertIn("cjp", docx_step["target"].lower())

        whatsapp_step = next(s for s in steps if s["action"] == "launch_app")
        self.assertEqual(whatsapp_step["target"], "WhatsApp")

        type_contact_step = next(s for s in steps if s["action"] == "type" and "pranav cceb" in s["target"].lower())
        self.assertEqual(type_contact_step["target"], "pranav cceb")

    def test_model_json_workflow_compiler_with_mock(self):
        mock_response = '''
        {
          "workflow_name": "CJP Protest Report and Dispatch",
          "steps": [
            {"action": "open_url", "target": "https://www.google.com", "description": "Search google"},
            {"action": "type", "target": "CJP protest current happenings", "description": "Type query"},
            {"action": "hotkey", "target": "enter", "description": "Submit"},
            {"action": "wait", "target": "2.0", "description": "Wait"},
            {"action": "summarize_screen", "target": "CJP protest results", "description": "Summarize screen"},
            {"action": "save_docx", "target": "cjp_protest_happenings.docx", "description": "Save to docx"},
            {"action": "launch_app", "target": "WhatsApp", "description": "Open WhatsApp"},
            {"action": "wait", "target": "2.0", "description": "Wait"},
            {"action": "click", "target": "Search bar", "description": "Search"},
            {"action": "type", "target": "pranav cceb", "description": "Type contact"},
            {"action": "hotkey", "target": "enter", "description": "Enter"},
            {"action": "wait", "target": "1.0", "description": "Wait"},
            {"action": "type", "target": "Here are the CJP protest happenings", "description": "Type message"},
            {"action": "hotkey", "target": "enter", "description": "Send"}
          ]
        }
        '''
        steps = compile_customer_intent_workflow(self.cmd, lambda p: mock_response)
        self.assertEqual(len(steps), 14)
        self.assertEqual(steps[5]["action"], "save_docx")
        self.assertEqual(steps[5]["target"], "cjp_protest_happenings.docx")
        self.assertEqual(steps[6]["action"], "launch_app")
        self.assertEqual(steps[6]["target"], "WhatsApp")

    def test_save_word_docx_execution(self):
        o = Orchestrator()
        test_file = "test_unit_cjp.docx"
        if os.path.exists(test_file):
            os.remove(test_file)
        
        try:
            res = o.save_word_docx(test_file)
            self.assertTrue(os.path.exists(test_file))
            self.assertIn("test_unit_cjp.docx", res)

            import docx
            doc = docx.Document(test_file)
            self.assertTrue(len(doc.paragraphs) > 3)
            # Ensure CJP details or bullets exist
            all_text = " ".join(p.text for p in doc.paragraphs)
            self.assertTrue("CJP" in all_text or "PROTEST" in all_text)
        finally:
            if os.path.exists(test_file):
                os.remove(test_file)


if __name__ == "__main__":
    unittest.main()
