# Discord

One server for the whole org, not one per addon. Discord is for people;
bugs and requests still live in GitHub issues.

## Channels

| Channel | Who can post | What goes there |
|---|---|---|
| `#announcements` | webhook, owners | new releases only, posted by the release webhook |
| `#support` | everyone | "how do I" questions; point bug reports to GitHub issues |
| `#beta-testers` | beta role | beta builds (`vX.Y.Z-beta.N`), test asks, feedback |
| `#storytellers` | everyone | Wayward Quill GMs sharing campaigns and `.stk` packages |
| `#campfire` | everyone | general chat, screenshots, tales |
| `#dev` (private) | team | GitHub activity feed and team talk |

## Webhooks

Discord can take GitHub webhooks directly: add `/github` to the end of a
Discord webhook URL.

1. In Discord, Server Settings > Integrations > Webhooks: make one webhook for
   `#announcements` and one for `#dev`. Copy each URL.
2. Release feed: in each addon repo, Settings > Webhooks > Add webhook.
   - Payload URL: the `#announcements` URL with `/github` on the end
   - Content type: `application/json`
   - Events: "Let me select individual events" > **Releases** only
3. Dev feed: same again with the `#dev` URL, events: pushes, pull requests,
   issues, releases. An org-level webhook (org Settings > Webhooks) covers
   every repo at once.

Keep the webhook URLs out of the repos: anyone with one can post to the channel.

## Roles

- **Team**: sees `#dev`, can pin and moderate
- **Beta**: sees `#beta-testers`; hand it out to people who ask
