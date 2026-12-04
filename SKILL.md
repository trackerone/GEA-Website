---
name: gea-website-development
description: Implement, review and test the GEA website according to MASTER.md, using a small static architecture, authentic imagery, accessible responsive design, SEO migration and GitHub Pages preview hosting.
---

# GEA website development

## Required reading
Read [MASTER.md](MASTER.md) before making changes. It defines product requirements, confirmed facts, open decisions and acceptance criteria. This skill defines implementation and verification, not new business requirements.

## Workflow
1. Inspect repository, current branch, existing files and relevant requirements. Read the approved visual reference before implementing its design. If absent, mark the visual work as blocked rather than silently inventing a replacement.
2. Make the smallest coherent change that delivers user value. Prefer reusable patterns and minimal dependencies. Do not add a backend, CMS or framework without a concrete need.
3. Use plain semantic HTML, CSS and minimal JavaScript as the initial implementation default; revisit only if justified. Keep URLs and asset paths compatible with GitHub Pages project subpaths and root-domain deployment.
4. Keep original images separate from generated derivatives. Check docs/image-import.json for provenance. Inspect the actual photo content before assigning filenames, alt text or claims about projects. Generate appropriately sized WebP/AVIF derivatives; do not overwrite originals. Do not deploy the entire original media archive.
5. Test locally or in CI; review actual rendered desktop and mobile views when possible. Commit meaningful changes with descriptive messages. Verify deployment independently; never equate a successful commit with a successful release.

## UI and accessibility
- Apply a consistent visual system via CSS custom properties; reuse navigation, buttons and typography. On About, prefer open editorial columns and restrained separators; no nested cards or redundant frames. Retain all source-derived content.
- Mobile-first responsive rules; no horizontal scrolling, clipped text or fixed desktop-only layouts.
- On desktop prioritize a compact, full-width homepage and About page with all required content visible in the initial viewport. Compare actual page dimensions and trust/footer positions; never satisfy a height test by removing approved content, clipping or reducing text below the shared type scale. Verify legacy content coverage against its source and retain approved images, links and factual sections. Allow natural overflow at smaller heights. Verify 1366×768, 1440×900, 1920×1080, 2560×1440, 3840×2160, and portrait desktop mode; do not treat a height-only check as visual approval. Share a version-specific live URL only after successful deployment and revision verification.
- Use semantic landmarks, keyboard navigation, visible focus, sufficient contrast, meaningful alt text, reduced-motion support and labeled form controls.
- If contact opens as a dialog, manage focus, Escape, close control, background interaction and focus restoration; provide direct phone/email fallbacks.
- Avoid decorative motion, carousels, invasive banners and hidden content unless justified.

## Performance and SEO
- Prefer responsive images with dimensions, srcset where useful, lazy loading below the fold and appropriate hero loading priority.
- Use unique titles/descriptions, one clear H1 per page, meaningful headings, crawlable links and descriptive content; avoid keyword stuffing.
- Keep test HTML noindex. Do not emit a production sitemap or incorrect canonical URLs for the preview. Production configuration must explicitly enable indexing and use the final domain.
- Keep old URL migration mapping in documentation; verify real redirects on final hosting.
- Use structured data only for verified facts. Avoid unnecessary third-party tracking, font requests and embeds.
- Test broken links and missing images on the actual GitHub Pages subpath.

## GEO and AEO
- Treat SEO, GEO and AEO as one people-first content workflow. Use visible direct answers, descriptive headings, concrete verified services and consistent business identity. Never invent cases, customers, prices or locations.
- Keep service information crawlable without JavaScript. Preserve compact homepage/Om GEA and use existing service pages for detailed questions.
- Review OAI-SearchBot access separately from GPTBot training preference; do not make test environments indexable. No special AI-only schema or llms.txt unless a supported need is demonstrated.
- Validate service/provider structured data against visible facts and the canonical business ID. Do not promise citations, rankings or review stars.
- Record evidence sources and repeatable post-launch measurement in docs/GEO.md; no third-party analytics without privacy review.

## Contact, privacy and security
- No credentials, API tokens, personal correspondence or private customer records in the public repository or client-side code.
- A static preview form must clearly state it does not send messages until an approved endpoint is connected. Never display a fake success state.
- For a live form, validate on the server, add abuse protection, handle success/failure and document data recipients and retention.
- Do not enable analytics or third-party services without reviewing privacy implications.
- Do not alter production DNS, email, hosting or the existing site without explicit authorization.

## Acceptance checklist
- [ ] Relevant MASTER requirements met and unresolved assumptions documented.
- [ ] Desktop, tablet and mobile navigation and layout work.
- [ ] Contact CTA, form behavior and fallback links verified.
- [ ] Actual GEA images reviewed, optimized and loaded correctly.
- [ ] No broken links, horizontal overflow or console errors.
- [ ] Keyboard access, focus, labels and contrast reviewed.
- [ ] Test indexing disabled; production SEO migration plan maintained.
- [ ] GEO/AEO answers visible, verified, crawlable and consistent; search/training controls and staging isolation tested.
- [ ] GitHub Pages deployment status and URL verified if applicable.
- [ ] Report changes, tests performed, blockers and what remains unverified.

## Scope discipline
Need-to-have before nice-to-have. Preserve the few-page strategy and direct path to contact. Do not claim unverified services, customer cases, guarantees or review statistics. Keep this file concise and update it only when a repeatable implementation lesson warrants a change.

## Service landing page checks
Each service has distinct local context and CTA, meaningful private/business content, relevant folder-driven images, trust band and a direct contact dialog. Test correct clicked gallery index, dynamic production data and service selection. Shared trust/contact facts are acceptable boilerplate; avoid identical substantive sales paragraphs. Do not equate geographic overlap with measured keyword cannibalization.

- For service layouts, test equal section edges within the shared page canvas and a balanced 2-column factual grid. Homepage copy and per-service crawlable links must fit without compromising verified viewport requirements. Do not duplicate the guarantee logo.
