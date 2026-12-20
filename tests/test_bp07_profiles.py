from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from arexon.context.profiles import plan_profile
from arexon.contracts.validation import ContractError


class ProfilePlanTests(unittest.TestCase):
    def test_profiles_keep_mandatory_order_and_reduce_only_optional_agents(self):
        required = {"instructions": ["first", "second"], "security_checks": ["local-scan"],
                    "tests": ["regression"], "agents": ["required-agent"],
                    "independent_review": True}
        optional = ["secondary-reader", "quality-check", "extra-research"]
        pins = set()
        for profile, limit in (("ECO", 0), ("BALANCED", 0), ("QUALITY", 1), ("DEEP AUDIT", 2)):
            with self.subTest(profile=profile):
                result = plan_profile(profile, required_work=required,
                                      optional_agents=optional, available_slots=3)
                self.assertEqual(result["required_work"], required)
                self.assertTrue(result["separate_review_reservation_required"])
                self.assertEqual(result["selected_optional_agents"], optional[:limit])
                self.assertEqual(result["deferred_optional_agents"], optional[limit:])
                pins.add(result["required_work_digest"])
        self.assertEqual(len(pins), 1)

    def test_unknown_profile_or_overlap_cannot_reclassify_mandatory_work(self):
        required = {"instructions": [], "security_checks": [], "tests": [],
                    "agents": ["required-agent"], "independent_review": True}
        with self.assertRaises(ContractError):
            plan_profile("QUALITY", required_work=required,
                         optional_agents=["required-agent"], available_slots=1)
        with self.assertRaises(ContractError):
            plan_profile("unknown", required_work=required, optional_agents=[], available_slots=1)
        result = plan_profile("DEEP AUDIT", required_work=required,
                              optional_agents=["extra"], available_slots=0)
        self.assertEqual(result["selected_optional_agents"], [])
        self.assertEqual(result["required_work"]["agents"], ["required-agent"])
