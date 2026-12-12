import unittest

from analyser import analyse, read_pdf
from courses import interview_videos, resume_videos


class ResumeTests(unittest.TestCase):
    def test_missing_headings(self):
        result = analyse("I have experience working with databases.")
        self.assertEqual(sum(result["points"].values()), 0)
        self.assertIsNone(result["track"])

    def test_section_aliases(self):
        result = analyse(
            "EDUCATION\nGoals\nWork Experience\nHobbies\nSkills: PHP\nProjects\nAwards"
        )
        self.assertEqual(sum(result["points"].values()), 100)
        self.assertEqual(result["track"], "Web development")

    def test_skill_boundaries(self):
        result = analyse("Machine learning, Python and Python")
        self.assertEqual(result["skills"], ["machine learning", "python"])
        self.assertEqual(result["track"], "Data science")

    def test_file_limit(self):
        with self.assertRaises(ValueError):
            read_pdf(bytes(5_000_001))

    def test_video_links(self):
        for link in interview_videos + resume_videos:
            self.assertEqual(link.count("https://"), 1)
