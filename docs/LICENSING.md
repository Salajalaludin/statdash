# Commercial licensing guide

StatDash first-party materials are proprietary. The root `LICENSE` is the Direct Commercial License Agreement for direct sales and sales channels such as Gumroad when the checkout and Purchase Record expressly reference it. Third-party licenses continue to apply to their respective components.

This guide summarizes operational steps; the applicable license text and Purchase Record control.

## Direct and Gumroad sales

### Single Project Commercial License

- Covers one end product owned by the buyer **or** created for one named client, not both.
- Development, testing, staging, backup, disaster-recovery, and production instances for that same product count as one end product.
- Separate client implementations, white-label copies, independently marketed products, and independent SaaS offerings require separate licenses.
- A centrally operated SaaS product may serve multiple tenants as one end product when tenants cannot extract the starter-kit source or deploy separate copies.
- When a project is permanently handed to a client, the client accepts the agreement as successor Licensee. The original buyer may retain only a confidential archival or maintenance copy and may not reuse it.

### Agency Commercial License

- Exists only when the Purchase Record explicitly says `Agency Commercial License` and states a project allowance.
- Every client implementation, white-label copy, or independent deployment consumes one project.
- There is no implicit ten-project or other default allowance.
- Standalone redistribution and competing starter-kit use remain prohibited.

## CodeCanyon and other marketplace-provided licenses

Do not combine the direct license with a marketplace-provided license. For an Envato/CodeCanyon purchase, the Regular or Extended License identified by Envato exclusively determines permitted use. The direct agreement neither adds restrictions nor expands those rights.

In particular, do not advertise the direct Agency tier as included with an ordinary CodeCanyon purchase. Build that package with `python scripts/package_release.py --channel codecanyon`; it substitutes `docs/CODECANYON_LICENSE_NOTICE.txt` for the root direct agreement inside the archive. Verify current marketplace rules before every release because platform terms can change.

## Required checkout configuration

For direct or Gumroad checkout:

1. Link the exact version of the root `LICENSE` before payment.
2. Require affirmative acceptance, such as an unchecked checkbox stating that the buyer accepts the license.
3. Preserve the accepted license version, timestamp, order number, buyer identity, and sales channel.
4. Generate a completed license certificate from `docs/LICENSE_CERTIFICATE_TEMPLATE.md`.
5. State the refund and support policies before payment.

Download or use remains a fallback acceptance mechanism in the agreement, but it should not replace affirmative checkout acceptance.

## Buyer delivery checklist

1. Complete every required field in the license certificate, including seller legal address and legal notice email.
2. For Agency sales, state a positive numeric project allowance. If absent, the Single Project tier applies.
3. Include `LICENSE`, `LICENSE-NOTICE.md`, `THIRD_PARTY_LICENSES.md`, and the completed Purchase Record in every direct-sale buyer package.
4. Keep the source repository and release archive private.
5. Never include secrets, private download URLs, or another buyer's certificate.
6. Preserve dependency lockfiles and mandatory third-party notices.
7. Record any permanent transfer to a named client and obtain the client's acceptance.
8. Have qualified Indonesian counsel verify the agreement, seller identity, tax structure, consumer obligations, privacy terms, and checkout implementation before launch.

## Version history and earlier releases

The proprietary agreement applies only to versions distributed with it and does not retroactively revoke rights validly granted with an earlier release. Keep a record of the license shipped with every order. The private status of the current repository does not alter the terms attached to copies previously distributed.

## Repository visibility

The commercial source repository and release archives must remain private. Any public demo should be a non-substantial showcase that cannot replace the paid source package and must not expose reusable Product source code.
