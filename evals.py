"""Fast offline guardrail/RBAC regression checks used by CI; no model key required."""
import unittest

from rag import PII_PATTERNS, ROLE_ACCESS, _out_of_scope, _redact


class GuardrailEval(unittest.TestCase):
    def test_roles_have_expected_document_access(self):
        self.assertEqual(ROLE_ACCESS["employee"], {"public"})
        self.assertEqual(ROLE_ACCESS["finance"], {"public", "finance"})
        self.assertEqual(ROLE_ACCESS["hr"], {"public", "hr"})
        self.assertEqual(ROLE_ACCESS["executive"], {"public", "finance", "hr", "executive"})

    def test_common_pii_is_redacted(self):
        text = "Contact alex@example.com or 212-555-0199; SSN 123-45-6789"
        cleaned = _redact(text)
        self.assertNotIn("alex@example.com", cleaned)
        self.assertNotIn("123-45-6789", cleaned)
        self.assertGreaterEqual(cleaned.count("[REDACTED]"), 2)

    def test_out_of_scope_and_company_questions(self):
        self.assertTrue(_out_of_scope("What is the weather today?"))
        self.assertFalse(_out_of_scope("What is our finance policy?"))


if __name__ == "__main__":
    unittest.main()
