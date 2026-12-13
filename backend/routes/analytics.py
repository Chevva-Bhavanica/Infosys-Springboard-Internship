
from datetime import date
from typing import Optional, Literal

from fastapi import APIRouter, HTTPException, Query

from analytics.analytics_service import (
    load_all_bugs,
    filter_bugs,
    get_overview,
    distribution,
    get_error_patterns,
    get_root_cause_patterns,
    get_remediation_patterns,
    get_trends,
    generated_timestamp,
)

from analytics.clustering import cluster_bugs


router = APIRouter(
    prefix="/analytics",
    tags=["Defect Pattern Analytics"]
)


def get_filtered_records(
    component: Optional[str] = None,
    severity: Optional[str] = None,
    priority: Optional[str] = None,
    exception_type: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    source: Optional[str] = None,
):
    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=400,
            detail="start_date cannot be later than end_date."
        )

    records = load_all_bugs()

    filters = {
        "component": component,
        "severity": severity,
        "priority": priority,
        "exception_type": exception_type,
        "start_date": start_date.isoformat() if start_date else None,
        "end_date": end_date.isoformat() if end_date else None,
        "source": source,
    }

    filtered = filter_bugs(records, **filters)

    return filtered, filters


def analytics_response(filters, data):
    return {
        "filters": filters,
        "data": data,
        "generated_at": generated_timestamp(),
    }


@router.get("/overview")
def analytics_overview(
    component: Optional[str] = None,
    severity: Optional[str] = None,
    priority: Optional[str] = None,
    exception_type: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    source: Optional[str] = None,
):
    records, filters = get_filtered_records(
        component, severity, priority, exception_type,
        start_date, end_date, source
    )

    return analytics_response(
        filters,
        get_overview(records)
    )


@router.get("/severity")
def analytics_severity(
    component: Optional[str] = None,
    severity: Optional[str] = None,
    priority: Optional[str] = None,
    exception_type: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    source: Optional[str] = None,
):
    records, filters = get_filtered_records(
        component, severity, priority, exception_type,
        start_date, end_date, source
    )

    return analytics_response(
        filters,
        distribution(records, "severity")
    )


@router.get("/components")
def analytics_components(
    component: Optional[str] = None,
    severity: Optional[str] = None,
    priority: Optional[str] = None,
    exception_type: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    source: Optional[str] = None,
):
    records, filters = get_filtered_records(
        component, severity, priority, exception_type,
        start_date, end_date, source
    )

    return analytics_response(
        filters,
        distribution(records, "component")
    )


@router.get("/errors")
def analytics_errors(
    component: Optional[str] = None,
    severity: Optional[str] = None,
    priority: Optional[str] = None,
    exception_type: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    source: Optional[str] = None,
):
    records, filters = get_filtered_records(
        component, severity, priority, exception_type,
        start_date, end_date, source
    )

    return analytics_response(
        filters,
        get_error_patterns(records)
    )


@router.get("/root-causes")
def analytics_root_causes(
    component: Optional[str] = None,
    severity: Optional[str] = None,
    priority: Optional[str] = None,
    exception_type: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    source: Optional[str] = None,
):
    records, filters = get_filtered_records(
        component, severity, priority, exception_type,
        start_date, end_date, source
    )

    return analytics_response(
        filters,
        get_root_cause_patterns(records)
    )


@router.get("/remediation")
def analytics_remediation(
    component: Optional[str] = None,
    severity: Optional[str] = None,
    priority: Optional[str] = None,
    exception_type: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    source: Optional[str] = None,
):
    records, filters = get_filtered_records(
        component, severity, priority, exception_type,
        start_date, end_date, source
    )

    return analytics_response(
        filters,
        get_remediation_patterns(records)
    )


@router.get("/trends")
def analytics_trends(
    interval: Literal["day", "month"] = "month",
    component: Optional[str] = None,
    severity: Optional[str] = None,
    priority: Optional[str] = None,
    exception_type: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    source: Optional[str] = None,
):
    records, filters = get_filtered_records(
        component, severity, priority, exception_type,
        start_date, end_date, source
    )

    filters["interval"] = interval

    return analytics_response(
        filters,
        get_trends(records, interval)
    )


@router.get("/clusters")
def analytics_clusters(
    eps: float = Query(default=0.30, gt=0, le=1),
    min_samples: int = Query(default=2, ge=2, le=20),
    component: Optional[str] = None,
    severity: Optional[str] = None,
    priority: Optional[str] = None,
    exception_type: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    source: Optional[str] = None,
):
    records, filters = get_filtered_records(
        component, severity, priority, exception_type,
        start_date, end_date, source
    )

    filters["eps"] = eps
    filters["min_samples"] = min_samples

    try:
        result = cluster_bugs(
            records,
            eps=eps,
            min_samples=min_samples
        )
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Semantic clustering failed: {str(exc)}"
        )

    return analytics_response(filters, result)
