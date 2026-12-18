---
name: website-brief-build
description: Prepare a sourced brief for a named Forge customer, build a new Forge website, or rebuild an existing customer site while preserving its content and URLs.
metadata:
  author: The Corner Factory SA <support@the-corner.swiss>
---

# Brief and build a Forge website

Follow the [website creation guidance](https://github.com/the-factory-forge/home/blob/main/docs/contracts.md#website-creation). When working in Forge home, locate the customer's checkout through `WEBSITES.md`. In a customer checkout, start with its `AGENTS.md`, `PRODUCT.md`, `DESIGN.md` and `docs/customer-notes.md` where present.

## Prepare the brief

Start with the customer's own materials. For a rebuild, inspect the existing pages, navigation and booking or contact flow. Resolve relevant gaps using sources suited to the question, such as a commercial register for a legal name or the provider's booking profile for an appointment link. Record the source and date when known. A directory entry is a public observation. An approval needs evidence from the customer.

- Identify the audience, differentiators, actual services and service area. Connect the visitor's main question to the intended action and its exact destination. Distinguish the languages offered on the website from those spoken when delivering a service.
- Capture the approved brand direction, assets available for use, translation sources and any provisional material. Explain how the proposed composition supports this customer's visitors. Include search topics grounded in their offer and label measured demand with its source.
- Reconcile older briefs with the latest confirmed decisions. Use the site's product and design records (typically `PRODUCT.md` and `DESIGN.md`) for approved scope, visitor goals and design decisions. Put dated interactions, source material and unanswered questions in `docs/customer-notes.md`. Link existing decisions there. Keep claims awaiting confirmation out of public copy.

For a brief, research request or implementation handoff, deliver the requested brief and stop before implementation. With no customer repository, return the brief in the requested format. Identify inputs that still affect a page, action or launch decision. For an implementation handoff, include the checkout and revision inspected, relevant extension points and checks.

## Implement the requested site

**New site.** For an empty customer checkout, follow [customer site setup](https://github.com/the-factory-forge/forge-template/blob/main/README.md#start-a-customer-site) and the [sync-template initialization workflow](https://github.com/the-factory-forge/forge-skills/blob/main/skills/sync-template/SKILL.md). Pin the verified template commit and inspect its foundation export before extraction. Follow the [site template guidance](https://github.com/the-factory-forge/home/blob/main/docs/contracts.md#site-template) for the customer's public-only or intranet scope. Register the new customer in Forge home's `WEBSITES.md` during onboarding. Create a remote repository only when requested. An existing generated checkout follows the in-place path below.

**Existing site.** Inspect the checkout at its actual revision, including local adaptations, routes, dictionaries, integrations and assets. Build in place using its stack and pinned tooling. A rebuild can use an empty destination while replacing a live site. In that case, apply both the new-site setup and the URL inventory.

Use the brief to choose the hero, page hierarchy, section order, typography and imagery. Reuse suitable Forge components and keep customer adaptations in the site. If the result repeats the starter or another site with only new branding and copy, revise the composition around this customer's primary action.

For a migration, capture each in-scope old URL and locale, its content decision (keep, rewrite or drop) and its final destination. Preserve useful paths, redirect changed paths permanently and directly to the corresponding page, and return 404 or 410 for retired content with no replacement. Record old-host changes that need the domain owner's access.

## Verify the build

Run the site's relevant checks. Verify copy, navigation and primary actions in each supported locale. Remove demo content, unconfirmed links and sample routes from public pages, metadata, structured data and discovery endpoints. For migrations, check old entry URLs, final navigation, canonical links, language alternates and sitemap against the inventory.

Inspect the rendered homepage and a representative inner page on mobile and desktop. Compare them with the brief, the starter and available relevant Forge examples. Record the pages, viewport sizes, structural differences and usability findings. Recheck revisions and report any blocked checks.

For a new intranet, tell the owner that Support is included. Report migration, private attachment storage, [dedicated GitHub App and repository](https://github.com/the-factory-forge/forge-skills/blob/main/skills/setup-github-access/SKILL.md), webhook, delivery, reconciliation and cleanup as verified or pending. Name missing environment keys without values. Saving a local ticket alone cannot verify delivery.

Deliver the working files, preview when available, checks performed and outstanding customer or publication inputs. Separate observed results from checks that still require access, such as redirects on an old host. Publication and domain handover follow the customer's authorization.
