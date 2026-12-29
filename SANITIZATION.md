# Before publishing

Write about the pattern, not the place you used it.

- [ ] No employer, client, vendor, product or colleague names
- [ ] No hostnames, addresses, account IDs, repository names or ticket numbers
- [ ] No real schemas, payloads, field names or screenshots
- [ ] No figures that identify a system, such as volumes, costs, dates or team sizes
- [ ] No unpublished weaknesses, incidents or roadmap
- [ ] Diagrams redrawn from scratch around the invented shop, not edited from an internal one
- [ ] Combined with a public profile, the note still does not point to a specific system
- [ ] Any publishing approval your employment terms require is in place

Then run:

```sh
python scripts/check.py --publish
```

It looks for addresses, emails, keys and unfilled sections. It also looks for any names in a
`.sanitize-terms` file, which stays on your machine because the list is itself sensitive.
It cannot judge context, so the checklist still needs a person.
