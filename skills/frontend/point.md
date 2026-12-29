# Point at the screen

For a round of small corrections in a React app: the user clicks a part, writes a note, and you get the exact element. The tool is [Agentation](https://github.com/benjitaylor/agentation) by Benji Taylor. Tried with version 3.1.2 on 2026-12-29: one click and one note gave the lines below, and the page made no request to the outside.

```
### 1. button "Export"
**Location:** #root > .sidebar > .export
**Feedback:** too close to the edge
```

1. **Ask first**, because it adds a package. Needs React 18 or newer and a computer, not a phone. Licence: PolyForm Shield, free to use as a tool, not open source. Never copy its code into a product.
2. `npm install -D agentation`, with the project's own package manager. Put it at the end of the root layout, only in development:

   ```tsx
   import { Agentation } from "agentation";
   {process.env.NODE_ENV === "development" && <Agentation />}
   ```

   With Vite use `import.meta.env.DEV`. Already there? Do not add it twice.
3. **Tell the user:** open the bar at the bottom right, click a part, write what should change, repeat, then press the copy button and paste it here. This needs no server and no connection.
4. **Work through the list.** Search for the class or the text to find the file. Fix one note at a time, look at the page, and answer with the same numbers. A note you did not follow gets a reason.
5. **Check the production build** once: the name `agentation` must not be in the files that ship. Ask at the end of the round whether to keep it.

Not React: ask for a screenshot with a mark on it, or use the select tool of the built-in browser if there is one.
