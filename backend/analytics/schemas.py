
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class AnalyticsFilters(BaseModel):
    component: Optional[str] = None
    severity: Optional[str] = None
    priority: Optional[str] = None
    exception_type: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    source: Optional[str] = None


class AnalyticsOverview(BaseModel):
    total_bugs: int = 0
    submitted_bugs: int = 0
    historical_bugs: int = 0
    duplicate_bugs: int = 0
    analyzed_bugs: int = 0
    source_breakdown: Dict[str, int] = Field(default_factory=dict)


class DistributionItem(BaseModel):
    name: str
    count: int
    percentage: float = 0.0


class DistributionResponse(BaseModel):
    total: int = 0
    items: List[DistributionItem] = Field(default_factory=list)


class ErrorPatternItem(BaseModel):
    exception_type: str
    count: int
    examples: List[str] = Field(default_factory=list)


class RootCausePatternItem(BaseModel):
    category: str
    count: int
    hypotheses: List[str] = Field(default_factory=list)
    average_confidence: Optional[float] = None


class TrendItem(BaseModel):
    period: str
    count: int


class TrendResponse(BaseModel):
    interval: str
    total: int = 0
    items: List[TrendItem] = Field(default_factory=list)


class BugClusterItem(BaseModel):
    cluster_id: str
    label: str
    bug_count: int
    source_breakdown: Dict[str, int] = Field(default_factory=dict)
    common_components: List[str] = Field(default_factory=list)
    common_exceptions: List[str] = Field(default_factory=list)
    representative_bugs: List[Dict[str, Any]] = Field(default_factory=list)


class ClusterResponse(BaseModel):
    total_bugs_clustered: int = 0
    total_clusters: int = 0
    algorithm: str
    items: List[BugClusterItem] = Field(default_factory=list)


class AnalyticsResponse(BaseModel):
    filters: AnalyticsFilters
    data: Dict[str, Any] = Field(default_factory=dict)
    generated_at: str
