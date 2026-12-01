from datetime import datetime, timezone
from unittest.mock import patch

from misago_pyjobs_aggregator_plugin.sources.solid_jobs import SolidJobsSource


def test_fetch_uses_client_and_applies_publication_boundary():
    # Model offers arriving from multiple pages through the client's iterator.
    offers = [
        {
            "jobOfferKey": "before-cutoff",
            "title": "Old Python job",
            "validFrom": "2025-11-30T23:59:59+00:00",
            "skills": [],
        },
        {
            "jobOfferKey": "on-cutoff",
            "title": "Python developer",
            "validFrom": "2025-12-01T00:00:00+00:00",
            "skills": [],
        },
        {
            "jobOfferKey": "after-cutoff",
            "title": "Senior Python developer",
            "validFrom": "2026-01-01T00:00:00+00:00",
            "skills": [],
        },
    ]
    with patch("misago_pyjobs_aggregator_plugin.solid_client.client.SolidJobsClient") as client_class:
        client = client_class.return_value
        client.get_all_offers.return_value = iter(offers)
        source = SolidJobsSource("campaign", page_size=25)

        jobs = list(source.fetch(datetime(2025, 12, 1, tzinfo=timezone.utc)))

    assert [job.job_id for job in jobs] == ["on-cutoff", "after-cutoff"]
    client_class.assert_called_once_with()
    client.get_all_offers.assert_called_once_with("IT", "campaign", page_size=25)
