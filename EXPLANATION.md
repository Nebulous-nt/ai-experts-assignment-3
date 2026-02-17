# Bug Explanation

## What was the bug?

When `oauth2_token` was a **dict** (e.g. `{"access_token": "stale", "expires_at": 0}`), the `Client.request()` method failed to refresh the token and failed to set the `Authorization` header. API requests silently went out without authentication.

## Why did it happen?

The refresh condition on line 30-32 of `http_client.py` was:

```python
if not self.oauth2_token or (
    isinstance(self.oauth2_token, OAuth2Token) and self.oauth2_token.expired
):
```

A non-empty dict is **truthy**, so `not self.oauth2_token` evaluates to `False`. The dict also fails `isinstance(..., OAuth2Token)`, so the second branch is `False` too. The entire condition is `False` — `refresh_oauth2()` is never called. Then `as_header()` is also skipped because the token is still a dict, not an `OAuth2Token`. No `Authorization` header is set.

## Why does the fix solve it?

Adding `or isinstance(self.oauth2_token, dict)` to the condition ensures that any dict-typed token is treated as stale and triggers `refresh_oauth2()`. After refresh, the token becomes a proper `OAuth2Token` instance, so `as_header()` runs and the `Authorization` header is set correctly.

## One edge case tests don't cover

If `oauth2_token` is set to some other unexpected type (e.g. a plain string or an integer), the current logic would not refresh it and no `Authorization` header would be set — similar to the original dict bug but for arbitrary non-`OAuth2Token` types.
