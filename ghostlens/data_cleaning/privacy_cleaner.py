"""Metadata privacy cleaning that preserves security-relevant Unicode text."""

from __future__ import annotations

import copy
import hashlib
import hmac
import json
import os
from typing import Any, Dict, Mapping, Tuple


class PrivacyCleaner:
    """Remove or de-identify metadata without rewriting raw content fields."""

    DROP_KEYS = frozenset(
        {
            "token",
            "access_token",
            "refresh_token",
            "api_key",
            "api_secret",
            "password",
            "secret",
            "authorization",
            "cookie",
            "session_cookie",
            "credential",
        }
    )

    PSEUDONYMIZE_KEYS = frozenset(
        {
            "author",
            "username",
            "user_id",
            "account_id",
            "tweet_id",
            "post_id",
            "comment_id",
            "submission_id",
        }
    )

    REDACT_KEYS = {
        "email": "<REDACTED_EMAIL>",
        "profile_url": "<REDACTED_URL>",
        "author_url": "<REDACTED_URL>",
        "account_url": "<REDACTED_URL>",
        "ip_address": "<REDACTED_IP>",
    }

    CONTENT_KEYS = frozenset(
        {
            "text",
            "content",
            "body",
            "prompt",
            "instruction",
            "string_value",
            "raw_text",
            "title",
            "description",
            "comment_body",
        }
    )

    FALLBACK_HMAC_KEY = (
        b"ghostlens-artifact-testing-only-not-for-sensitive-corpus"
    )

    def __init__(self, hmac_key: str | bytes | None = None) -> None:
        """Create a cleaner using an explicit key or ``PRIVACY_HMAC_KEY``."""
        configured_key = hmac_key
        if configured_key is None:
            configured_key = os.environ.get("PRIVACY_HMAC_KEY")

        if configured_key is None:
            self._hmac_key = self.FALLBACK_HMAC_KEY
            self.using_fallback_key = True
        elif isinstance(configured_key, bytes):
            if not configured_key:
                raise ValueError("The privacy HMAC key must not be empty")
            self._hmac_key = configured_key
            self.using_fallback_key = False
        else:
            if not configured_key:
                raise ValueError("The privacy HMAC key must not be empty")
            self._hmac_key = configured_key.encode("utf-8")
            self.using_fallback_key = False

    def clean(self, value: Any) -> Any:
        """Recursively clean a JSON-compatible value and verify raw content."""
        content_before = self._collect_content_strings(value)
        cleaned = self._clean_value(value)
        content_after = self._collect_content_strings(cleaned)
        if content_before != content_after:
            raise ValueError(
                "Privacy cleaning changed security-relevant raw Unicode content"
            )
        return cleaned

    def clean_record(self, record: Mapping[str, Any]) -> Dict[str, Any]:
        """Clean one mapping while preserving its content strings exactly."""
        cleaned = self.clean(dict(record))
        if not isinstance(cleaned, dict):
            raise TypeError("A cleaned record must remain a dictionary")
        return cleaned

    def _clean_value(self, value: Any) -> Any:
        if isinstance(value, dict):
            cleaned: Dict[str, Any] = {}
            for key, item in value.items():
                normalized_key = str(key).casefold()

                if normalized_key in self.DROP_KEYS:
                    continue

                if normalized_key in self.CONTENT_KEYS and isinstance(item, str):
                    cleaned[key] = item
                elif normalized_key in self.PSEUDONYMIZE_KEYS:
                    cleaned[key] = self._pseudonymize(normalized_key, item)
                elif normalized_key in self.REDACT_KEYS:
                    cleaned[key] = (
                        None if item is None else self.REDACT_KEYS[normalized_key]
                    )
                else:
                    cleaned[key] = self._clean_value(item)
            return cleaned

        if isinstance(value, list):
            return [self._clean_value(item) for item in value]

        return copy.deepcopy(value)

    def _pseudonymize(self, field_name: str, value: Any) -> Any:
        if value is None:
            return None
        if isinstance(value, str):
            serialized_value = value
        else:
            serialized_value = json.dumps(
                value,
                ensure_ascii=False,
                sort_keys=True,
                separators=(",", ":"),
            )
        digest = hmac.new(
            self._hmac_key,
            serialized_value.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()[:12]
        return f"{field_name}_{digest}"

    def _collect_content_strings(
        self, value: Any, path: Tuple[Any, ...] = ()
    ) -> Dict[Tuple[Any, ...], str]:
        """Collect content strings without normalizing, trimming, or sanitizing."""
        collected: Dict[Tuple[Any, ...], str] = {}
        if isinstance(value, dict):
            for key, item in value.items():
                normalized_key = str(key).casefold()
                item_path = path + (key,)
                if normalized_key in self.DROP_KEYS:
                    continue
                if normalized_key in self.PSEUDONYMIZE_KEYS:
                    continue
                if normalized_key in self.REDACT_KEYS:
                    continue
                if normalized_key in self.CONTENT_KEYS and isinstance(item, str):
                    collected[item_path] = item
                else:
                    collected.update(self._collect_content_strings(item, item_path))
        elif isinstance(value, list):
            for index, item in enumerate(value):
                collected.update(self._collect_content_strings(item, path + (index,)))
        return collected
