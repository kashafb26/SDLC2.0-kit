class SyncError(Exception):
    """Base error for timesheet sync."""


class UpstreamError(SyncError):
    """An external service failed or returned something unexpected."""
