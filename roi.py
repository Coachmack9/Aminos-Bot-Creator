"""Simple, transparent ROI math for the client summary. Uses only numbers the client gave us."""


def estimate_roi(missed_calls_per_week, close_rate_pct, avg_job_value, weeks_per_month=4.33):
    """Return the monthly revenue at risk from missed calls, or None if inputs are missing.

    This is an illustrative estimate: missed calls x close rate x average job value.
    """
    if not missed_calls_per_week or not avg_job_value:
        return None
    close_rate = max(0.0, min(close_rate_pct or 0, 100)) / 100
    if close_rate == 0:
        return None
    monthly_missed = missed_calls_per_week * weeks_per_month
    jobs_lost = monthly_missed * close_rate
    return {
        "missed_calls_per_month": round(monthly_missed),
        "jobs_lost_per_month": round(jobs_lost, 1),
        "revenue_at_risk_per_month": round(jobs_lost * avg_job_value),
        "revenue_at_risk_per_year": round(jobs_lost * avg_job_value * 12),
    }


def format_roi(roi):
    """One plain-English block for the summary, or an empty string."""
    if not roi:
        return ""
    return (
        f"About {roi['missed_calls_per_month']} calls a month go unanswered. "
        f"At your close rate that is roughly {roi['jobs_lost_per_month']} jobs, "
        f"or ${roi['revenue_at_risk_per_month']:,} a month (${roi['revenue_at_risk_per_year']:,} a year) "
        f"in work going to the next company on the list. This is an estimate from the numbers you gave us."
    )
