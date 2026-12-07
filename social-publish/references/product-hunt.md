# Product Hunt

Structured product listing plus authentic maker participation. Inspect the authenticated live submission flow first—when live form counters/media rules disagree with Help Center docs (e.g., live 500-char Description vs. Help Center's older 260-char note), record the discrepancy and follow the live form.

## Primary URL priority

Choose in order (verify signed-out that it is public, current, and understandable before download):
1. Maintained public product/landing page explaining the product with direct access.
2. Open-source repo root when its README functions as the product page with install/release access.
3. Store listing only when no better product page exists.

Never use a release tag, changelog, article, press link, README anchor, or direct binary as primary URL; put store/installer links in **Download link**.

## Form-aligned `POST.md` structure

Mirror the live submission sections verbatim with current character counts and truthful `None`/`Skipped` markers:
- **Main info:** Launch name (watch auto-imported repo metadata overwriting product name), benefit-led Tagline, Primary URL + rationale + `+ Add more links`, Open source (Yes/No), dedicated Launch X account (leave blank if none—no unrelated personal handle), concise Description (product, audience, differentiator—not a feature dump), exact selectable Launch tags (never invent missing topics), and First comment (see Maker boundary below).
- **Images & media:** Square Thumbnail (verify live spec; inspected flow: `240x240`, JPG/PNG/GIF `<= 2 MB`), ordered Gallery images (at least 3 recommended; mark social-preview image; first establishes product, rest show distinct proof), optional Video/Loom (`None` if no real clip), optional Interactive demo (`None` if none).
- **Makers & Shoutouts:** Submitter role (Hunter only vs. Hunter + Maker), verified PH contributor usernames (`None` if solo), optional Shoutouts only for tools genuinely used (`None` otherwise).
- **Extras & Investors:** Pricing (`Free` / `Paid` / `Paid with free trial/plan`), Promo code (`None` unless real), Funding (`Bootstrapped` / `YC` / `Venture backed`—only if verified, else leave unselected). Record `Connect with Investors` as `Skipped` unless explicitly requested from verified facts.
- **Launch checklist:** Mirror required vs. strongly recommended items and record **Create draft** vs. **Schedule launch for later** (never click either under this skill).

## Maker comment & launch conduct

- **No AI-generated Maker comment:** Product Hunt prohibits AI-generated comments. Never produce a ready-to-paste Maker comment—create `MAKER-NOTES.md` with fact-only prompts, source facts, and a rough outline so the maker writes personally in their own words.
- **Conduct:** Share organically; never ask for upvotes, coordinate voting, mass-message, offer incentives, or use voting services. Recommend a genuine personal profile and avoid duplicate submissions.

## Package (`product-hunt/`)

- `POST.md`: form-aligned fields, live counts, URL rationale, asset order, truthful `None`/`Skipped` values.
- `MAKER-NOTES.md`: fact-only outline for the maker's own first comment.
- `CHECKLIST.md`: live steps, account gate, required/recommended items, schedule, no-upvote guardrails.
- `assets/`: square icon + `>= 2` properly sized gallery images.

## First-party references (verify live)

- How to post: https://help.producthunt.com/en/articles/479557-how-to-post-a-product
- Featuring: https://help.producthunt.com/en/articles/9883485-product-hunt-featuring-guidelines
- Commenting: https://help.producthunt.com/en/articles/10030102-commenting-guidelines
- Sharing / Upvotes / Removals: https://help.producthunt.com/en/articles/2690626-how-do-i-share-my-post · https://help.producthunt.com/en/articles/484935-can-i-ask-my-community-friends-family-to-upvote-a-product · https://help.producthunt.com/en/articles/3539992-why-was-my-comment-or-post-removed
