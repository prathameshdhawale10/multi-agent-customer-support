# Technical Support

## Getting Started

1. **Sign up** at https://app.example.com/signup.
2. **Create a workspace** — choose a name and invite your team.
3. **Install the desktop app** (optional) from https://example.com/download for Windows, macOS, or Linux.
4. **Connect integrations** from Settings → Integrations (Slack, Jira, GitHub supported).

## Common Error Codes

### ERR-401: Authentication Failed
Your session has expired or your credentials are invalid. **Fix:** Log out, clear browser cache, and log back in. If the issue persists, reset your password at Settings → Security → Reset Password.

### ERR-403: Permission Denied
You don't have access to the requested resource. **Fix:** Contact your workspace admin to request the appropriate role (Viewer, Editor, or Admin).

### ERR-500: Internal Server Error
An unexpected error occurred on our side. **Fix:** Wait 5 minutes and retry. If it continues, check our status page at https://status.example.com or contact support.

### ERR-429: Rate Limit Exceeded
You've made too many requests in a short period. **Fix:** Wait 60 seconds before retrying. If you need higher limits, upgrade to the Professional or Enterprise plan.

## API Integration

Our REST API is available at `https://api.example.com/v2`. Authentication uses Bearer tokens generated from Settings → API Keys. Rate limits are 100 requests/minute on Starter, 1000/minute on Professional, and custom on Enterprise.

Full API documentation: https://docs.example.com/api

## Performance Issues

If the application is running slowly:
1. Check your internet connection speed (minimum 5 Mbps recommended).
2. Clear browser cache and disable unused extensions.
3. Try a different browser (Chrome, Firefox, Edge are fully supported).
4. If using the desktop app, ensure it's updated to the latest version.

## Data Export

You can export all your data from Settings → Account → Export Data. Exports are generated in JSON or CSV format and delivered via email within 24 hours.

## Two-Factor Authentication (2FA)

Enable 2FA from Settings → Security → Two-Factor Authentication. We support authenticator apps (Google Authenticator, Authy) and SMS verification. Recovery codes are provided during setup — store them securely.

## Browser Compatibility

Fully supported: Chrome 90+, Firefox 88+, Safari 14+, Edge 90+. Partial support: Opera, Brave. Not supported: Internet Explorer.
