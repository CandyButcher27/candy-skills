# Look up what the browser can do now

Menus, dialogs, tooltips, tabs, carousels, scroll effects, page transitions, form checks and dark mode are often built in by now, and your memory may be a year old. Look before you write JavaScript or add a package for one. Needs Node 22.

```bash
npx -y modern-web-guidance@1.0.5 search "small menu that opens from a button" --telemetry=false
npx -y modern-web-guidance@1.0.5 retrieve "menu" --telemetry=false     # prints a file path: read that file
```

- Search words go to nobody with `--telemetry=false`. Still leave out names of clients and products.
- Read what the guide says about browser support. For a browser that lacks the feature, the page must still work, only plainer.
- One or two lookups for a page, for the parts that need them. An existing component of the project wins.
- The version is fixed on purpose. `tune-up` raises it after a look at what changed.

Tool: GoogleChrome/modern-web-guidance (Apache-2.0, guides CC-BY 4.0).
