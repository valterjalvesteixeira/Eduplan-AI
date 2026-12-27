import copy
import json
import unittest
from types import SimpleNamespace
from src.education_policy import SOCIAL_SHAPE
from review_fixtures import pass_verdict
from src.project_planner import build_project_context, generate_project, validate_project
from src.project_exports import project_pdf, render_project

def inputs(**kw):
    data = dict(theme="Biodiversity", goal="Study local species", audience="11–13", duration=90,
                language="en", city="London", country="United Kingdom", student_count=25,
                sessions=4, work_mode="group", group_size=4, species_count=10)
    data.update(kw)
    return data

def fixture(c):
    return dict(social_learning=SOCIAL_SHAPE.copy(), title="London biodiversity", overview="Explore local woodland species.",
                objectives=["Compare species using evidence."], teacher_materials=["Printed source cards"], student_materials=["Research notebook"],
                student_brief="Research each assigned species.", deliverable="Sourced species portfolio and presentation.",
                work_guidance=["Record your own contribution."], adaptations=["Printed sources"], verification=["Check local records"],
                sessions=[dict(title=f"Research {i+1}", steps=[dict(minutes=c["duration_minutes"]-(c["presentation_minutes"] if i==c["sessions"]-1 else 0), activity="Compare evidence")], worksheet=["What evidence supports your conclusion?"], evidence="Research notes") for i in range(c["sessions"])],
                rubric=[dict(criterion="Evidence",weight=50,levels=["Missing","Partial","Accurate","Evaluated"]),dict(criterion="Communication",weight=50,levels=["Missing","Partial","Clear","Precise"])])

class ProjectTests(unittest.TestCase):
    def test_london_project_and_balanced_groups(self):
        c=build_project_context(**inputs())
        self.assertEqual(c["total_minutes"],360)
        self.assertEqual(len(c["species"]),10)
        self.assertEqual(len({s["scientific_name"] for s in c["species"]}),10)
        self.assertEqual(sum(c["group_sizes"]),25)
        self.assertTrue(all(len(a["species_slots"])==10 for a in c["assignments"]))
        self.assertEqual(c["presentation_minutes"],30)
    def test_unsupported_location_and_class_distribution(self):
        c=build_project_context(**inputs(city="Paris",country="France",species_scope="whole_class",work_mode="individual"))
        self.assertEqual(c["species"],[])
        self.assertEqual(c["species_sources"],[])
        self.assertEqual(set.union(*(set(a["species_slots"]) for a in c["assignments"])),set(range(1,11)))
        self.assertEqual(c["presentation_mode"],"parallel_gallery")
    def test_reject_invalid(self):
        for kwargs in (dict(sessions=9),dict(group_size=26),dict(species_count=21),dict(student_count=0)):
            with self.assertRaises(ValueError):
                build_project_context(**inputs(**kwargs))
        c=build_project_context(**inputs())
        for corrupt in ("time","weight","count"):
            p=fixture(c)
            if corrupt=="time": p["sessions"][-1]["steps"][0]["minutes"]=90
            if corrupt=="weight": p["rubric"][0]["weight"]=30
            if corrupt=="count": p["sessions"].pop()
            with self.assertRaises(ValueError): validate_project(p,c)
    def test_end_to_end_mock_and_exports(self):
        c=build_project_context(**inputs())
        calls=[]
        def create(**kw):
            calls.append(kw)
            return SimpleNamespace(choices=[SimpleNamespace(finish_reason="stop",message=SimpleNamespace(content=json.dumps(fixture(c) if len(calls)==1 else pass_verdict())))])
        client=SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
        result=generate_project(client=client,**inputs())
        self.assertEqual(len(calls),2)
        self.assertIn("Quercus robur",render_project(result,"en"))
        self.assertIn("30 min",render_project(result,"en"))
        for lang in ("en","pt","es","fr"):
            for student in (False,True):
                self.assertTrue(project_pdf(result,lang,student).startswith(b"%PDF-"))
    def test_no_catalog_overflow(self):
        c=build_project_context(**inputs(species_count=11))
        self.assertFalse(c["species"])

if __name__=="__main__":
    unittest.main()
