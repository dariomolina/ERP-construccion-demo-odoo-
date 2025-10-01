# Initialize Sentry for Odoo server if SENTRY_DSN is provided
# This module can be loaded as a server-wide module via ODOO_SERVER_WIDE_MODULES

import os

try:
    import sentry_sdk
    from sentry_sdk.integrations.logging import LoggingIntegration
except Exception:  # pragma: no cover
    sentry_sdk = None  # type: ignore


def _init_sentry() -> None:
    if sentry_sdk is None:
        return

    dsn = os.getenv("SENTRY_DSN", "").strip()
    if not dsn:
        return

    environment = os.getenv("SENTRY_ENVIRONMENT", "development")
    release = os.getenv("SENTRY_RELEASE", "local")
    traces_sample_rate = float(os.getenv("SENTRY_TRACES_SAMPLE_RATE", "0.0"))

    # Capture warnings and errors from Python logging
    logging_integration = LoggingIntegration(
        level=os.getenv("SENTRY_LOG_LEVEL", "WARNING"),  # breadcrumb level
        event_level=os.getenv("SENTRY_EVENT_LEVEL", "ERROR"),  # event level
    )

    sentry_sdk.init(
        dsn=dsn,
        environment=environment,
        release=release,
        integrations=[logging_integration],
        traces_sample_rate=traces_sample_rate,
        send_default_pii=False,
    )


# Initialize on import (safe no-op if SDK missing or DSN not set)
try:
    _init_sentry()
except Exception:  # pragma: no cover
    # Never block Odoo boot due to Sentry issues
    pass










