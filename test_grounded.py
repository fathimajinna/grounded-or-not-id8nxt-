import unittest
from grounded import check, omissions

POLICY = (
    "Items may be returned within 30 days of delivery for a full refund. "
    "Items must be unused and in original packaging. "
    "Refunds are issued to the original payment method within 5 business days. "
    "Gift cards and digital downloads are not refundable. "
    "Customers pay return shipping unless the item arrived damaged."
)


def verdicts(answer):
    return [v.verdict for v in check(POLICY, answer)]


class GroundedTests(unittest.TestCase):
    # --- the three required cases ---
    def test_supported(self):
        self.assertEqual(verdicts("You can return items within 30 days of delivery for a full refund."), ["supported"])

    def test_unsupported(self):
        self.assertEqual(verdicts("Customers can bring returned items to any store location for instant store credit."), ["unsupported"])

    def test_in_between(self):
        # the 30 days is in the policy, but 'store credit' is not (policy says refund)
        self.assertEqual(verdicts("Items can be returned within 30 days of delivery for store credit."), ["partial"])

    # --- stretches ---
    def test_contradicted_number(self):
        self.assertEqual(verdicts("Items can be returned within 45 days of delivery for a full refund."), ["contradicted"])

    def test_contradicted_negation(self):
        self.assertEqual(verdicts("Gift cards and digital downloads are refundable."), ["contradicted"])

    def test_compound_claim_is_split(self):
        # each half is judged on its own. The 24-hour half is caught; the "always free"
        # half is only 'unsupported' (not 'contradicted') - a documented limitation.
        self.assertEqual(verdicts("Returns are always free, and we refund you in 24 hours."),
                         ["unsupported", "contradicted"])
        self.assertEqual(verdicts("Items can be returned within 30 days of delivery, and we send a free replacement automatically."),
                         ["supported", "off_topic"])

    def test_off_topic(self):
        self.assertEqual(verdicts("The weather in Chennai is lovely this week."), ["off_topic"])

    def test_omission(self):
        om = omissions(POLICY, "You can return items within 30 days of delivery for a full refund.")
        self.assertTrue(any("5 business days" in o for o in om))


if __name__ == "__main__":
    unittest.main()