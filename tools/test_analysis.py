import unittest
from datetime import date
from decimal import Decimal as D
from analysis import read, pos_totals, topic_summary, forecast_summary, first_qualifying_check


class PortfolioTests(unittest.TestCase):
    def test_source_counts_and_ticket_sizes(self):
        systems, (count, total, average) = pos_totals(read('pos'))
        self.assertEqual((count, total), (387452, D('3966591.67')))
        self.assertEqual({round(v[2], 2) for v in systems.values()}, {D('10.24')})
        self.assertEqual(average, total/count)
        self.assertEqual(set(systems), {row['pos'] for row in read('audit')})

    def test_repeated_pos_cannot_double_sales(self):
        with self.assertRaises(ValueError):
            pos_totals(read('pos') * 2)

    def test_threshold_sensitivity(self):
        events = read('incident')
        self.assertEqual(first_qualifying_check(events, 2),'14:22')
        for k in range(3,9):
            self.assertEqual(first_qualifying_check(events, k),'14:37')
        self.assertIsNone(first_qualifying_check(events, 9))

    def test_only_reconstructions_count(self):
        events = [e for e in read('incident') if e['stage'] != 'Reconstructed check']
        self.assertIsNone(first_qualifying_check(events, 1))

    def test_topic_changes_match_two_marginal_totals(self):
        t = topic_summary(read('topic_pairs'))
        topic = next(r for r in read('evaluation') if r['dimension']=='Main topic')
        self.assertEqual((t['reviews'], t['initial'], t['revised']),
            tuple(int(topic[x]) for x in ['review_count','initial_agreements','revised_agreements']))
        self.assertEqual((t['both_match'],t['gained_match'],t['lost_match'],t['neither_matches']),
                         (46,2,0,2))
        self.assertEqual((t['unique_texts'],t['unique_initial_matches'],t['unique_revised_matches']),
                         (48,44,46))

    def test_daily_directions_and_magnitudes(self):
        s = forecast_summary(read('forecast'))
        self.assertEqual((s['n'],s['inside'],s['low'],s['high']), (11,10,8,3))
        self.assertEqual((s['net'],s['absolute']), (D('1460.65'),D('3824.75')))
        self.assertEqual(s['max_percent'],date(2026,12,6))
        self.assertEqual(s['max_dollars'],date(2026,12,7))
        self.assertEqual((round(s['mae'],2),round(s['mape']*100,2)), (D('347.70'),D('3.43')))

    def test_excluding_creation_date(self):
        s = forecast_summary(read('forecast'), after=date(2026,11,30))
        self.assertEqual((s['n'],s['inside']), (10,9))
        self.assertEqual((round(s['mae'],2),round(s['mape']*100,2)), (D('336.56'),D('3.37')))

    def test_missing_actuals_do_not_count(self):
        with self.assertRaises(ValueError):
            forecast_summary(read('forecast')[-3:])


if __name__ == '__main__':
    unittest.main()
