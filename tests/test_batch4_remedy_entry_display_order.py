import unittest
from core.remedy_entry_format import remedy_sections, SECTION_ORDER

class RemedyEntryDisplayOrderTests(unittest.TestCase):
    def test_remedy_sections_follow_purpose_usage_process_order(self):
        entry={"purpose":"Purpose","use":"Usage","process":"Process"}
        result=remedy_sections(entry)
        self.assertEqual(tuple(label for label,_ in result),("PURPOSE","TRADITIONAL USAGE","PERFORMING / CHANTING PROCESS"))
        self.assertEqual(tuple(value for _,value in result),("Purpose","Usage","Process"))
    def test_missing_optional_text_is_rendered_as_empty(self):
        self.assertEqual(remedy_sections({"purpose":"P"})[1][1],"")
    def test_non_mapping_entry_is_rejected(self):
        with self.assertRaises(TypeError): remedy_sections([])

if __name__=="__main__": unittest.main()
