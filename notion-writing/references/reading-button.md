# Set up the Notion reading tracker

Only change the database schema or layout within the authorized scope. Check existing properties and reuse the shared header layout.

- **Standard properties on every user database** (visible / `Always show` in shared page header alongside `Agent`, uncluttered in outer views; standalone non-database pages are exempt):
  - `Mark as read` (`button`): Increments `Times read` (`let(count, This page.Times read, if(empty(count), 1, count + 1))`) and stamps `Last read` with `Time triggered`.
  - `Times read` (`number`, plain; description: *"Add one after a careful read of this page."*).
  - `Last read` (`date`; description: *"Date/time this page was last carefully read."*).
- **Strictly human-owned:** Leave `Times read` and `Last read` empty on new pages, preserve existing values on edits/migrations, and **never** click `Mark as read` or auto-fill/increment them.
- **UI wiring:** REST API can add `Times read` and `Last read`, but creating/wiring the `Mark as read` button and page-header visibility require Notion UI configuration and rendered verification.
- In the UI, verify the action targets this page, inspect both assignments and confirm header visibility without triggering the button. Read back existing values and report any missing setup.
