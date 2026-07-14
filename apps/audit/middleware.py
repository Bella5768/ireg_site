"""Middleware d'audit - trace toutes les actions authentifiees.

Enregistre : user, IP, path, methode HTTP, user-agent.
La description detaillee des actions metier (create/update/delete)
sera enrichie via des signaux Django dans les apps concernees.
"""
from __future__ import annotations

import logging

logger = logging.getLogger("ireg.audit")


def get_client_ip(request) -> str | None:
    xff = request.META.get("HTTP_X_FORWARDED_FOR")
    if xff:
        return xff.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


class AuditMiddleware:
    """Rattache l'IP a la requete + log leger des actions POST/PUT/DELETE."""

    # Chemins ignores pour eviter le bruit
    IGNORED_PREFIXES = ("/static/", "/media/", "/__debug__/", "/favicon.ico")

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.client_ip = get_client_ip(request)

        response = self.get_response(request)

        try:
            self._log_if_relevant(request, response)
        except Exception as exc:  # noqa: BLE001
            logger.warning("Audit middleware error: %s", exc)

        return response

    def _log_if_relevant(self, request, response):
        path = request.path or ""
        if any(path.startswith(p) for p in self.IGNORED_PREFIXES):
            return
        if request.method not in {"POST", "PUT", "PATCH", "DELETE"}:
            return

        user = getattr(request, "user", None)
        who = user.email if getattr(user, "is_authenticated", False) else "anonyme"
        logger.info(
            "AUDIT %s %s %s ip=%s status=%s ua=%s",
            who,
            request.method,
            path,
            request.client_ip,
            response.status_code,
            request.META.get("HTTP_USER_AGENT", "")[:120],
        )
