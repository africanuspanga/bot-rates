"""Tests for which date a BOT rate belongs to. Run: python -m unittest discover scraper"""
import unittest

from bot_rates import last_posted, resolve


def r(usd):
    return {"USD": [usd - 1, usd + 1, usd], "EUR": [usd, usd + 2, usd + 1]}


THU, FRI, SAT, SUN, MON, TUE = (f"2026-12-{d}" for d in ("10", "11", "12", "13", "14", "15"))


class Resolve(unittest.TestCase):
    def check(self, day, page, archive, stored, current, upcoming):
        rates, nxt = resolve(day, page, archive, stored)
        self.assertEqual(rates[day], current)
        self.assertEqual(nxt, upcoming)
        return rates

    def test_daytime_archive_still_repeats_yesterday(self):
        self.check(FRI, r(11), {THU: r(10), FRI: r(10)}, None, r(11), None)

    def test_daytime_archive_has_no_row_yet(self):
        self.check(FRI, r(11), {"2026-12-09": r(9), THU: r(10)}, None, r(11), None)

    def test_evening_page_shows_next_rate(self):
        self.check(FRI, r(14), {THU: r(10), FRI: r(11)}, r(11), r(11), r(14))

    def test_evening_corrects_a_wrongly_saved_rate(self):
        self.check(FRI, r(14), {THU: r(10), FRI: r(11)}, r(14), r(11), r(14))

    def test_weekend_keeps_mondays_rate(self):
        rates = self.check(SUN, r(14), {THU: r(10), FRI: r(11), SAT: r(11), SUN: r(11)}, None, r(14), None)
        self.assertNotIn(SAT, rates)  # the archive's Saturday row is only a repeat of Friday

    def test_monday_evening_archive_backfills_weekend(self):
        rates = self.check(MON, r(15), {THU: r(10), FRI: r(11), SAT: r(14), SUN: r(14), MON: r(14)}, None, r(14), r(15))
        self.assertEqual(rates[SAT], r(14))

    def test_evening_after_a_weekday_holiday(self):
        # Mon was a holiday, so the archive gives Mon and Tue the same row once Tue is posted
        self.check(TUE, r(16), {FRI: r(11), SAT: r(15), SUN: r(15), MON: r(15), TUE: r(15)}, r(15), r(15), r(16))

    def test_last_posted_unknown(self):
        self.assertIsNone(last_posted({FRI: r(11)}))


if __name__ == "__main__":
    unittest.main()
