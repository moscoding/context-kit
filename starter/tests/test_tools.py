import unittest

from agent.tools import run


class ToolsTest(unittest.TestCase):
    def test_search_reports_the_count(self):
        self.assertTrue(run("search_tickets", {"query": "возврат"}).startswith("найдено: 27"))

    def test_search_shows_ticket_ids(self):
        self.assertIn("T-00", run("search_tickets", {"query": "возврат"}))

    def test_get_ticket(self):
        self.assertIn("T-0042", run("get_ticket", {"id": "T-0042"}))

    def test_missing_order_is_an_error_text(self):
        self.assertIn("не найден", run("get_order", {"id": "O-9999"}))

    def test_log_keeps_the_error_line(self):
        self.assertIn("ERROR refunds: order O-0017", run("read_log"))

    def test_unknown_tool(self):
        self.assertIn("не найден", run("drop_database"))
